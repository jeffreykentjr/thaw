## H. HEADER
t=0-16975 unit_id=econ-screen-v1/heuristic_E133B50_k28/s20_a1 controller=heuristic condition=heuristic_E133B50_k28 config=econ_m133_b50_1x arm=k28 K=28 jitter_cv=0.5 seed=20
t=0-16975 outcome=loss survival=16975/18000 realized_gap=38.40 cv=0.74 dispatches=441 log_steps=381 deposits(bin)=114
t=0-16975 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-16975 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-16975 digest_version=1.1 est_tokens=6743 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=15 B=15 (OBS t=2007) I=100.0
t=3600 20% T=16 P=20 B=26 (OBS t=3516) I=100.0
t=5400 30% T=15 P=22 B=23 (OBS t=5501) I=100.0
t=7200 40% T=16 P=16 B=20 (OBS t=7006) I=100.0
t=9000 50% T=14 P=16 B=15 (OBS t=9009) I=100.0
t=10800 60% T=20 P=9 B=11 (OBS t=11023) I=100.0
t=12600 70% T=12 P=6 B=7 (OBS t=12510) I=100.0
t=14400 80% T=8 P=0 B=9 (OBS t=14515) I=74.6
t=16200 90% T=10 P=2 B=5 (OBS t=16047) I=1.9
t=1496 power first <= 25% (controller critical= readout)
t=6063 thermal first <= 25% (controller critical= readout)
t=10367 power first <= 10% (controller critical= readout)
t=13150 biofilter first <= 25% (controller critical= readout)
t=14235 power first <= 0% (controller critical= readout)
t=14147 integrity first < 100 (99.90)
t=16975 integrity floor 0.00
t=16975 DEATH killing lane (last critical readout): power (1% at t=16870)

## T. TRIP/CYCLE TABLE
t=21-1196 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 446t in 4 spans
t=1196-2096 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 134t in 2 spans
t=2096-3244 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 243t in 4 spans
t=3244-4361 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 382t in 4 spans
t=4361-5454 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 375t in 5 spans
t=5454-6459 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 342t in 5 spans
t=6459-7501 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 311t in 5 spans
t=7501-8451 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 298t in 5 spans
t=8451-9762 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 389t in 5 spans
t=9762-10587 A0.C10 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 203t in 3 spans
t=10587-11699 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 230t in 5 spans
t=11699-12854 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 336t in 5 spans
t=12854-14103 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 292t in 5 spans
t=14103-15256 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 273t in 5 spans
t=15256-16491 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 528t in 5 spans
t=16491-16987 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-16975 A0 SUMMARY cycles=16 gathers/trip={2: 1, 4: 15} zone_lanes={'T': 16, 'P': 34, 'B/T': 12} mean_cycle=1060t idle=4782t (28.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 62, 'noop': 15, 'process': 58, 'deposit': 58}
t=67-1244 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 457t in 5 spans
t=1244-2365 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 296t in 5 spans
t=2365-3592 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 337t in 5 spans
t=3592-4646 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 403t in 5 spans
t=4646-5729 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 388t in 5 spans
t=5729-6768 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 374t in 5 spans
t=6768-7664 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 244t in 4 spans
t=7664-8816 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 416t in 5 spans
t=8816-9823 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 357t in 5 spans
t=9823-11073 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 497t in 5 spans
t=11073-12241 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 338t in 5 spans
t=12241-13374 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 270t in 5 spans
t=13374-15056 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 327t in 5 spans
t=15056-16431 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 502t in 5 spans
t=16431-16987 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-16975 A1 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'T': 20, 'P': 32, 'B/T': 8} mean_cycle=1128t idle=5253t (30.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 60, 'noop': 14, 'process': 56, 'deposit': 56}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=14147-14955 E.2 integrity 100.0->19.1 (declining)
t=14235 E.3 power at 0% (offline) per controller critical= readout | agents: A0 route>Z3 move, A1 Z0 move
t=15687-15858 E.4 integrity 19.1->1.9 (declining)
t=16956-16975 E.5 integrity 1.9->0.0 (declining)
t=16987 E.6 end of metrics log outcome=loss
t=16184-16975 TERMINAL SEGMENT (last 15 logged steps):
t=16184 A1 deposit critical=power(5%) energy=100
t=16215 A0 process critical=power(6%) energy=100
t=16255 A1 process critical=power(5%) energy=100
t=16293 A0 deposit critical=power(5%) energy=100
t=16324 A1 deposit critical=power(6%) energy=100
t=16366 A0 process critical=power(8%) energy=100
t=16445 A0 deposit critical=power(6%) energy=100
t=16633 A1 gather critical=power(5%) energy=100
t=16680 A1 gather critical=power(5%) energy=100
t=16722 A0 gather critical=power(4%) energy=100
t=16764 A1 gather critical=power(3%) energy=99
t=16790 A0 gather critical=power(3%) energy=100
t=16800 A1 gather critical=power(3%) energy=99
t=16820 A0 gather critical=power(2%) energy=99
t=16870 A0 gather critical=power(1%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=38 {'move_to': 2, 'gather': 16, 'noop': 3, 'process': 9, 'deposit': 8} bin_action_starts=33 | per-agent A0:20 A1:18
t=1800-3600 log_steps=46 {'deposit': 16, 'process': 15, 'noop': 3, 'gather': 12} bin_action_starts=33 | per-agent A0:24 A1:22
t=3600-5400 log_steps=43 {'gather': 12, 'noop': 4, 'process': 14, 'deposit': 13} bin_action_starts=32 | per-agent A0:22 A1:21
t=5400-7200 log_steps=44 {'deposit': 13, 'process': 12, 'gather': 16, 'noop': 3} bin_action_starts=36 | per-agent A0:22 A1:22
t=7200-9000 log_steps=45 {'process': 14, 'noop': 3, 'deposit': 14, 'gather': 14} bin_action_starts=35 | per-agent A0:21 A1:24
t=9000-10800 log_steps=38 {'gather': 9, 'noop': 4, 'process': 13, 'deposit': 12} bin_action_starts=28 | per-agent A0:17 A1:21
t=10800-12600 log_steps=40 {'deposit': 12, 'gather': 14, 'process': 11, 'noop': 3} bin_action_starts=31 | per-agent A0:21 A1:19
t=12600-14400 log_steps=37 {'process': 11, 'gather': 12, 'deposit': 11, 'noop': 3} bin_action_starts=29 | per-agent A0:20 A1:17
t=14400-16200 log_steps=36 {'gather': 9, 'process': 12, 'deposit': 12, 'noop': 3} bin_action_starts=26 | per-agent A0:19 A1:17
t=16200-18000 log_steps=14 {'process': 3, 'deposit': 3, 'gather': 8} bin_action_starts=15 | per-agent A0:8 A1:6
t=0-16975 critical-lane priority flips per 1000 ticks: 0:4 2000:1 3000:1 4000:1 5000:1 6000:1 8000:2 9000:1 13000:2
t=0-16975 gathers in a zone not serving the critical lane at dispatch: 9/122

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=47 A1 move_to critical=thermal(40%) energy=100
t=170 A0 gather critical=thermal(38%) energy=100
t=221 A1 gather critical=thermal(38%) energy=100
t=233 A0 gather critical=thermal(38%) energy=99
t=253 A1 gather critical=thermal(37%) energy=99
t=277 A0 gather critical=thermal(37%) energy=98
t=278 A1 gather critical=thermal(37%) energy=98
t=330 A0 gather critical=thermal(37%) energy=97
t=368 A1 gather critical=thermal(36%) energy=97
t=600 A0 noop critical=thermal(34%) energy=91
t=610 A0 process critical=thermal(34%) energy=92
t=647 A1 noop critical=thermal(34%) energy=91
t=681 A0 deposit critical=thermal(33%) energy=100
t=694 A1 process critical=biofilter(37%) energy=98
t=738 A0 process critical=biofilter(37%) energy=100
t=775 A1 deposit critical=thermal(36%) energy=100
t=809 A0 deposit critical=biofilter(36%) energy=100
t=838 A1 process critical=biofilter(36%) energy=100
t=874 A0 process critical=power(36%) energy=100
t=922 A1 deposit critical=power(35%) energy=100
t=946 A0 deposit critical=power(34%) energy=100
t=995 A1 process critical=power(34%) energy=100
t=1027 A0 process critical=power(33%) energy=100
t=1061 A1 deposit critical=power(33%) energy=100
t=1111 A0 deposit critical=power(32%) energy=100
t=1142 A1 process critical=power(31%) energy=100
t=1196 A1 deposit critical=power(30%) energy=100
t=1378 A0 gather critical=power(27%) energy=100
t=1394 A0 gather critical=power(27%) energy=100
t=1413 A0 gather critical=power(27%) energy=99
t=1452 A1 gather critical=power(26%) energy=100
t=1496 A0 gather critical=power(25%) energy=99
t=1510 A1 gather critical=power(25%) energy=100
t=1577 A1 gather critical=power(24%) energy=99
t=1633 A1 gather critical=power(23%) energy=99
t=1761 A0 noop critical=power(21%) energy=91
t=1785 A0 process critical=power(21%) energy=94
t=1819 A0 deposit critical=power(20%) energy=99
t=1834 A0 process critical=power(26%) energy=100
t=1897 A0 deposit critical=power(25%) energy=100
t=1929 A1 noop critical=power(30%) energy=94
t=1951 A0 process critical=power(30%) energy=100
t=1980 A1 process critical=power(30%) energy=100
t=2007 A0 deposit critical=power(29%) energy=100
t=2028 A0 process critical=biofilter(31%) energy=100
t=2046 A1 deposit critical=biofilter(31%) energy=100
t=2070 A1 process critical=biofilter(30%) energy=100
t=2071 A0 deposit critical=biofilter(30%) energy=100
t=2147 A1 deposit critical=biofilter(30%) energy=100
t=2182 A1 process critical=biofilter(30%) energy=100
t=2221 A1 deposit critical=biofilter(30%) energy=100
t=2259 A1 process critical=biofilter(30%) energy=100
t=2317 A1 deposit critical=biofilter(29%) energy=100
t=2367 A0 gather critical=biofilter(29%) energy=100
t=2395 A0 gather critical=biofilter(29%) energy=99
t=2429 A0 gather critical=biofilter(29%) energy=99
t=2451 A0 gather critical=biofilter(29%) energy=98
t=2635 A1 gather critical=biofilter(28%) energy=100
t=2663 A1 gather critical=biofilter(28%) energy=99
t=2682 A1 gather critical=biofilter(28%) energy=99
t=2731 A1 gather critical=biofilter(27%) energy=98
t=2840 A0 noop critical=biofilter(27%) energy=94
t=2861 A0 process critical=biofilter(27%) energy=97
t=2895 A0 deposit critical=biofilter(27%) energy=100
t=2926 A0 process critical=biofilter(31%) energy=100
t=2963 A0 deposit critical=biofilter(30%) energy=100
t=2985 A0 process critical=biofilter(34%) energy=100
t=3030 A0 deposit critical=biofilter(34%) energy=100
t=3073 A0 process critical=thermal(37%) energy=100
t=3115 A1 noop critical=thermal(37%) energy=90
t=3143 A0 deposit critical=thermal(37%) energy=100
t=3178 A1 process critical=thermal(36%) energy=99
t=3230 A1 deposit critical=thermal(36%) energy=100
t=3273 A1 process critical=thermal(35%) energy=100
t=3311 A1 deposit critical=thermal(35%) energy=100
t=3333 A1 process critical=thermal(35%) energy=100
t=3390 A0 gather critical=thermal(34%) energy=100
t=3415 A1 deposit critical=thermal(34%) energy=100
t=3437 A0 gather critical=thermal(34%) energy=99
t=3460 A1 process critical=thermal(33%) energy=100
t=3516 A0 gather critical=thermal(33%) energy=98
t=3518 A1 deposit critical=thermal(33%) energy=100
t=3579 A0 gather critical=thermal(32%) energy=97
t=3763 A1 gather critical=thermal(30%) energy=100
t=3780 A1 gather critical=thermal(30%) energy=99
t=3803 A1 gather critical=thermal(30%) energy=98
t=3821 A0 noop critical=thermal(30%) energy=91
t=3847 A1 gather critical=thermal(30%) energy=97
t=3866 A0 process critical=thermal(29%) energy=97
t=3941 A0 deposit critical=thermal(29%) energy=100
t=4001 A0 process critical=thermal(32%) energy=100
t=4052 A0 deposit critical=thermal(31%) energy=100
t=4103 A1 noop critical=power(31%) energy=93
t=4137 A0 process critical=power(30%) energy=100
t=4154 A1 process critical=power(30%) energy=100
t=4172 A0 deposit critical=power(30%) energy=100
t=4185 A0 process critical=power(29%) energy=100
t=4202 A1 deposit critical=power(29%) energy=100
t=4223 A1 process critical=power(29%) energy=100
t=4260 A0 deposit critical=power(28%) energy=100
t=4307 A1 deposit critical=power(27%) energy=100
t=4379 A1 process critical=power(26%) energy=100
t=4435 A1 deposit critical=power(25%) energy=100
t=4452 A1 process critical=power(25%) energy=100
t=4532 A0 gather critical=power(24%) energy=100
t=4565 A1 deposit critical=power(23%) energy=100
t=4590 A0 gather critical=power(23%) energy=100
t=4645 A0 gather critical=power(22%) energy=99
t=4675 A0 gather critical=power(21%) energy=99
t=4820 A1 gather critical=power(19%) energy=100
t=4852 A1 gather critical=power(18%) energy=100
t=4885 A1 gather critical=power(18%) energy=99
t=4914 A1 gather critical=power(17%) energy=99
t=4939 A0 noop critical=power(17%) energy=93
t=5010 A0 process critical=power(16%) energy=100
t=5053 A0 deposit critical=power(15%) energy=100
t=5100 A0 process critical=power(20%) energy=100
t=5149 A0 deposit critical=power(20%) energy=100
t=5178 A0 process critical=power(25%) energy=100
t=5201 A1 noop critical=power(25%) energy=90
t=5235 A1 process critical=power(24%) energy=95
t=5265 A0 deposit critical=power(24%) energy=100
t=5310 A1 deposit critical=power(29%) energy=100
t=5338 A0 process critical=thermal(33%) energy=100
t=5380 A1 process critical=thermal(32%) energy=100
t=5395 A0 deposit critical=thermal(32%) energy=100
t=5459 A1 deposit critical=thermal(31%) energy=100
t=5476 A1 process critical=thermal(31%) energy=100
t=5522 A1 deposit critical=thermal(31%) energy=100
t=5573 A1 process critical=thermal(30%) energy=100
t=5615 A0 gather critical=thermal(30%) energy=100
t=5651 A1 deposit critical=thermal(29%) energy=100
t=5675 A0 gather critical=thermal(29%) energy=99
t=5722 A0 gather critical=thermal(29%) energy=98
t=5742 A0 gather critical=thermal(29%) energy=97
t=5883 A1 gather critical=thermal(27%) energy=100
t=5915 A1 gather critical=thermal(27%) energy=99
t=5955 A1 gather critical=thermal(26%) energy=98
t=5977 A0 noop critical=thermal(26%) energy=92
t=5991 A1 gather critical=thermal(26%) energy=97
t=6012 A0 process critical=thermal(26%) energy=97
t=6063 A0 deposit critical=thermal(25%) energy=100
t=6090 A0 process critical=thermal(27%) energy=100
t=6139 A0 deposit critical=thermal(27%) energy=100
t=6173 A0 process critical=thermal(28%) energy=100
t=6238 A0 deposit critical=thermal(28%) energy=100
t=6254 A1 noop critical=thermal(29%) energy=92
t=6306 A0 process critical=thermal(29%) energy=100
t=6319 A1 process critical=thermal(29%) energy=100
t=6352 A0 deposit critical=thermal(28%) energy=100
t=6390 A1 deposit critical=thermal(30%) energy=100
t=6467 A1 process critical=thermal(31%) energy=100
t=6504 A1 deposit critical=thermal(31%) energy=100
t=6538 A1 process critical=thermal(33%) energy=100
t=6576 A1 deposit critical=thermal(32%) energy=100
t=6611 A1 process critical=thermal(34%) energy=100
t=6643 A0 gather critical=thermal(34%) energy=100
t=6673 A1 deposit critical=thermal(33%) energy=100
t=6716 A0 gather critical=thermal(35%) energy=99
t=6772 A0 gather critical=thermal(34%) energy=98
t=6802 A0 gather critical=thermal(34%) energy=97
t=6911 A1 gather critical=power(33%) energy=100
t=6939 A1 gather critical=power(32%) energy=99
t=6982 A1 gather critical=power(31%) energy=98
t=7006 A1 gather critical=power(31%) energy=97
t=7050 A0 noop critical=power(30%) energy=90
t=7079 A0 process critical=power(30%) energy=95
t=7111 A0 deposit critical=power(29%) energy=99
t=7150 A0 process critical=power(29%) energy=100
t=7183 A0 deposit critical=power(28%) energy=100
t=7224 A0 process critical=power(28%) energy=100
t=7274 A1 noop critical=power(27%) energy=98
t=7312 A0 deposit critical=power(26%) energy=100
t=7342 A1 process critical=power(26%) energy=100
t=7350 A0 process critical=power(25%) energy=100
t=7385 A1 deposit critical=power(25%) energy=100
t=7419 A0 deposit critical=power(24%) energy=100
t=7470 A1 process critical=power(23%) energy=100
t=7505 A1 deposit critical=power(23%) energy=100
t=7506 A1 process critical=power(23%) energy=100
t=7537 A1 deposit critical=power(22%) energy=100
t=7576 A1 process critical=power(22%) energy=100
t=7623 A1 deposit critical=power(21%) energy=100
t=7680 A0 gather critical=power(20%) energy=100
t=7711 A0 gather critical=power(20%) energy=100
t=7731 A0 gather critical=power(19%) energy=99
t=7753 A0 gather critical=power(19%) energy=99
t=7846 A1 gather critical=power(17%) energy=100
t=7882 A1 gather critical=power(17%) energy=100
t=7935 A1 gather critical=power(16%) energy=99
t=7981 A1 gather critical=power(15%) energy=99
t=8013 A0 noop critical=power(15%) energy=90
t=8046 A0 process critical=power(14%) energy=95
t=8101 A0 deposit critical=power(13%) energy=100
t=8135 A0 process critical=power(19%) energy=100
t=8176 A0 deposit critical=power(18%) energy=100
t=8191 A0 process critical=power(24%) energy=100
t=8227 A0 deposit critical=power(23%) energy=100
t=8260 A1 noop critical=power(29%) energy=91
t=8299 A0 process critical=power(28%) energy=100
t=8309 A1 process critical=power(28%) energy=98
t=8349 A0 deposit critical=power(27%) energy=100
t=8397 A1 deposit critical=power(32%) energy=100
t=8472 A1 process critical=biofilter(33%) energy=100
t=8523 A1 deposit critical=thermal(33%) energy=100
t=8563 A1 process critical=thermal(32%) energy=100
t=8641 A1 deposit critical=thermal(32%) energy=100
t=8699 A1 process critical=thermal(31%) energy=100
t=8734 A0 gather critical=thermal(31%) energy=100
t=8761 A1 deposit critical=thermal(30%) energy=100
t=8773 A0 gather critical=thermal(30%) energy=99
t=8812 A0 gather critical=thermal(30%) energy=99
t=8844 A0 gather critical=thermal(30%) energy=98
t=8965 A1 gather critical=thermal(28%) energy=100
t=8982 A1 gather critical=thermal(28%) energy=99
t=9009 A1 gather critical=thermal(28%) energy=98
t=9056 A1 gather critical=thermal(27%) energy=97
t=9233 A0 noop critical=thermal(26%) energy=91
t=9287 A0 process critical=thermal(25%) energy=99
t=9326 A1 noop critical=thermal(25%) energy=95
t=9372 A0 deposit critical=thermal(24%) energy=100
t=9402 A1 process critical=power(26%) energy=100
t=9431 A0 process critical=power(25%) energy=100
t=9450 A1 deposit critical=power(25%) energy=100
t=9479 A1 process critical=power(25%) energy=100
t=9512 A0 deposit critical=power(24%) energy=100
t=9515 A1 deposit critical=power(24%) energy=100
t=9553 A0 process critical=power(23%) energy=100
t=9604 A1 process critical=power(23%) energy=100
t=9632 A0 deposit critical=power(22%) energy=100
t=9635 A0 process critical=power(22%) energy=100
t=9684 A1 deposit critical=power(21%) energy=100
t=9698 A0 deposit critical=power(21%) energy=100
t=9720 A1 process critical=power(21%) energy=100
t=9796 A1 deposit critical=power(19%) energy=100
t=9951 A0 gather critical=power(17%) energy=100
t=9997 A1 gather critical=power(16%) energy=100
t=10028 A0 gather critical=power(16%) energy=100
t=10059 A1 gather critical=power(15%) energy=100
t=10120 A1 gather critical=power(14%) energy=99
t=10153 A1 gather critical=power(13%) energy=99
t=10304 A0 noop critical=power(11%) energy=91
t=10367 A0 process critical=power(10%) energy=100
t=10410 A0 deposit critical=power(9%) energy=100
t=10436 A1 noop critical=power(15%) energy=93
t=10477 A0 process critical=power(14%) energy=100
t=10508 A1 process critical=power(14%) energy=100
t=10519 A0 deposit critical=power(13%) energy=100
t=10616 A1 deposit critical=power(14%) energy=100
t=10645 A1 process critical=power(17%) energy=100
t=10713 A1 deposit critical=power(16%) energy=100
t=10750 A1 process critical=power(18%) energy=100
t=10784 A0 gather critical=power(17%) energy=100
t=10822 A1 deposit critical=power(17%) energy=100
t=10889 A0 gather critical=power(17%) energy=100
t=10912 A1 process critical=power(17%) energy=100
t=10946 A0 gather critical=power(16%) energy=99
t=10998 A1 deposit critical=power(16%) energy=100
t=11023 A0 gather critical=power(17%) energy=99
t=11249 A1 gather critical=power(14%) energy=100
t=11266 A1 gather critical=power(13%) energy=100
t=11329 A0 noop critical=power(12%) energy=95
t=11345 A1 gather critical=power(12%) energy=99
t=11358 A0 process critical=power(12%) energy=99
t=11403 A1 gather critical=power(11%) energy=99
t=11453 A0 deposit critical=power(10%) energy=100
t=11500 A0 process critical=power(13%) energy=100
t=11532 A0 deposit critical=power(13%) energy=100
t=11557 A0 process critical=power(14%) energy=100
t=11600 A0 deposit critical=power(14%) energy=100
t=11616 A0 process critical=power(16%) energy=100
t=11647 A0 deposit critical=power(15%) energy=100
t=11763 A1 noop critical=power(15%) energy=98
t=11794 A1 process critical=power(15%) energy=100
t=11843 A1 deposit critical=power(14%) energy=100
t=11876 A1 process critical=power(15%) energy=100
t=11901 A0 gather critical=power(15%) energy=100
t=11941 A1 deposit critical=power(14%) energy=100
t=11942 A0 gather critical=power(16%) energy=100
t=11950 A1 process critical=power(16%) energy=100
t=11987 A0 gather critical=power(15%) energy=99
t=12029 A1 deposit critical=power(15%) energy=100
t=12059 A0 gather critical=power(16%) energy=99
t=12110 A1 process critical=power(15%) energy=100
t=12199 A1 deposit critical=power(14%) energy=100
t=12378 A0 noop critical=power(13%) energy=92
t=12411 A0 process critical=power(12%) energy=97
t=12441 A1 gather critical=power(12%) energy=100
t=12469 A0 deposit critical=power(12%) energy=100
t=12510 A1 gather critical=power(13%) energy=100
t=12550 A0 process critical=power(12%) energy=100
t=12588 A1 gather critical=power(12%) energy=99
t=12599 A0 deposit critical=power(11%) energy=100
t=12634 A0 process critical=power(13%) energy=100
t=12655 A1 gather critical=power(12%) energy=99
t=12683 A0 deposit critical=power(12%) energy=100
t=12767 A0 process critical=power(13%) energy=100
t=12802 A0 deposit critical=power(12%) energy=100
t=12964 A1 noop critical=power(11%) energy=92
t=12996 A1 process critical=power(11%) energy=97
t=13073 A1 deposit critical=power(10%) energy=100
t=13078 A1 process critical=power(12%) energy=100
t=13107 A0 gather critical=power(11%) energy=100
t=13119 A1 deposit critical=power(11%) energy=100
t=13150 A1 process critical=biofilter(12%) energy=100
t=13185 A0 gather critical=biofilter(11%) energy=99
t=13203 A1 deposit critical=biofilter(11%) energy=100
t=13230 A0 gather critical=biofilter(11%) energy=99
t=13231 A1 process critical=biofilter(11%) energy=100
t=13270 A0 gather critical=biofilter(11%) energy=98
t=13294 A1 deposit critical=biofilter(11%) energy=100
t=13636 A1 gather critical=power(8%) energy=100
t=13671 A0 noop critical=power(8%) energy=90
t=13693 A1 gather critical=power(7%) energy=99
t=13748 A0 process critical=power(7%) energy=100
t=13758 A1 gather critical=power(6%) energy=99
t=13814 A1 gather critical=power(5%) energy=98
t=13823 A0 deposit critical=power(5%) energy=100
t=13846 A0 process critical=power(5%) energy=100
t=13903 A0 deposit critical=power(4%) energy=100
t=13921 A0 process critical=power(4%) energy=100
t=13982 A0 deposit critical=power(3%) energy=100
t=13990 A0 process critical=power(3%) energy=100
t=14051 A0 deposit critical=power(2%) energy=100
t=14235 A1 noop critical=power(0%) energy=92
t=14267 A1 process critical=power(0%) energy=96
t=14303 A0 gather critical=power(0%) energy=100
t=14331 A0 gather critical=power(0%) energy=100
t=14371 A0 gather critical=power(0%) energy=99
t=14394 A1 deposit critical=power(0%) energy=100
t=14424 A0 gather critical=power(0%) energy=99
t=14460 A1 process critical=power(0%) energy=100
t=14605 A1 deposit critical=power(0%) energy=100
t=14645 A1 process critical=power(0%) energy=100
t=14754 A0 noop critical=power(0%) energy=97
t=14773 A1 deposit critical=power(0%) energy=100
t=14809 A0 process critical=power(0%) energy=100
t=14838 A1 process critical=power(0%) energy=100
t=14955 A0 deposit critical=power(0%) energy=100
t=14983 A1 deposit critical=power(6%) energy=100
t=15018 A0 process critical=power(5%) energy=100
t=15066 A0 deposit critical=power(4%) energy=100
t=15074 A0 process critical=power(6%) energy=100
t=15123 A0 deposit critical=power(5%) energy=100
t=15173 A0 process critical=power(6%) energy=100
t=15214 A0 deposit critical=power(6%) energy=100
t=15277 A1 gather critical=power(7%) energy=100
t=15307 A1 gather critical=power(6%) energy=100
t=15334 A1 gather critical=power(6%) energy=99
t=15384 A1 gather critical=power(5%) energy=99
t=15447 A0 gather critical=power(4%) energy=100
t=15500 A0 gather critical=power(3%) energy=100
t=15538 A0 gather critical=power(2%) energy=99
t=15557 A0 gather critical=power(2%) energy=99
t=15700 A1 noop critical=power(0%) energy=91
t=15733 A1 process critical=power(0%) energy=96
t=15823 A0 noop critical=power(0%) energy=91
t=15858 A1 deposit critical=power(0%) energy=100
t=15889 A0 process critical=power(3%) energy=100
t=15924 A1 process critical=power(3%) energy=100
t=15973 A0 deposit critical=power(2%) energy=100
t=15997 A1 deposit critical=power(4%) energy=100
t=16047 A0 process critical=power(5%) energy=100
t=16081 A1 process critical=power(4%) energy=100
t=16133 A0 deposit critical=power(3%) energy=100
t=16184 A1 deposit critical=power(5%) energy=100
t=16215 A0 process critical=power(6%) energy=100
t=16255 A1 process critical=power(5%) energy=100
t=16293 A0 deposit critical=power(5%) energy=100
t=16324 A1 deposit critical=power(6%) energy=100
t=16366 A0 process critical=power(8%) energy=100
t=16445 A0 deposit critical=power(6%) energy=100
t=16633 A1 gather critical=power(5%) energy=100
t=16680 A1 gather critical=power(5%) energy=100
t=16722 A0 gather critical=power(4%) energy=100
t=16764 A1 gather critical=power(3%) energy=99
t=16790 A0 gather critical=power(3%) energy=100
t=16800 A1 gather critical=power(3%) energy=99
t=16820 A0 gather critical=power(2%) energy=99
t=16870 A0 gather critical=power(1%) energy=99
