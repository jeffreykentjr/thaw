## H. HEADER
t=0-3500 unit_id=behavior-heuristic-ref-v1/heuristic_LATSTRESS_k7/s2_a1 controller=heuristic condition=heuristic_LATSTRESS_k7 config=latstress_1x arm=k7 K=7 jitter_cv=0.0 seed=2
t=0-3500 outcome=win survival=3500/3500 realized_gap=7.75 cv=0.53 dispatches=452 log_steps=392 deposits(bin)=120
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3500 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-3500 digest_version=1.1 est_tokens=6681 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=350 10% T=22 P=28 B=14 (OBS t=505) I=100.0
t=700 20% T=22 P=28 B=14 (OBS t=505) I=100.0
t=1050 30% T=19 P=8 B=25 (OBS t=1002) I=100.0
t=1400 40% T=16 P=13 B=19 (OBS t=1500) I=100.0
t=1750 50% T=16 P=13 B=19 (OBS t=1500) I=100.0
t=2100 60% T=13 P=11 B=14 (OBS t=2003) I=100.0
t=2450 70% T=13 P=8 B=16 (OBS t=2500) I=100.0
t=2800 80% T=11 P=6 B=11 (OBS t=3004) I=100.0
t=3150 90% T=11 P=6 B=11 (OBS t=3004) I=89.2
t=3500 100% T=8 P=0 B=5 (OBS t=3501) I=84.2
t=1044 power first <= 25% (controller critical= readout)
t=2213 power first <= 10% (controller critical= readout)
t=2899 power first <= 0% (controller critical= readout)
t=3207 thermal first <= 25% (controller critical= readout)
t=3361 thermal first <= 10% (controller critical= readout)
t=2863 integrity first < 100 (99.85)
t=3501 integrity floor 84.10
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=3-227 A0.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=227-458 A0.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=458-717 A0.C3 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 106t in 5 spans
t=717-941 A0.C4 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=941-1172 A0.C5 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=1172-1396 A0.C6 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=1396-1627 A0.C7 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=1627-1851 A0.C8 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=1851-2110 A0.C9 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 106t in 5 spans
t=2110-2341 A0.C10 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=2341-2572 A0.C11 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=2572-2796 A0.C12 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=2796-3034 A0.C13 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 99t in 5 spans
t=3034-3265 A0.C14 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=3265-3489 A0.C15 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=3489-3501 A0.C16 Z0>Z3 8t | ABORTED no gather
t=0-3500 A0 SUMMARY cycles=16 gathers/trip={0: 1, 4: 15} zone_lanes={'T': 24, 'P': 28, 'B/T': 8} mean_cycle=219t idle=1583t (45.2%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 60, 'noop': 15, 'process': 60, 'deposit': 60}
t=10-234 A1.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=234-465 A1.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=465-724 A1.C3 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 106t in 5 spans
t=724-948 A1.C4 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=948-1179 A1.C5 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=1179-1403 A1.C6 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=1403-1634 A1.C7 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=1634-1858 A1.C8 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=1858-2117 A1.C9 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 106t in 5 spans
t=2117-2348 A1.C10 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=2348-2579 A1.C11 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=2579-2803 A1.C12 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 106t in 5 spans
t=2803-3041 A1.C13 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 101t in 5 spans
t=3041-3272 A1.C14 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 106t in 5 spans
t=3272-3496 A1.C15 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 103t in 5 spans
t=3496-3501 A1.C16 Z0>? ?t | ABORTED no gather
t=0-3500 A1 SUMMARY cycles=16 gathers/trip={0: 1, 4: 15} zone_lanes={'T': 24, 'P': 28, 'B/T': 8} mean_cycle=218t idle=1590t (45.4%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 60, 'noop': 15, 'process': 60, 'deposit': 60}

## E. EVENT LOG
t=2863-2934 E.1 integrity 100.0->89.2 (declining)
t=2899 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=3468-3501 E.3 integrity 89.2->84.1 (declining, until end)
t=3501 E.4 end of metrics log outcome=win
t=3417-3500 TERMINAL SEGMENT (last 10 logged steps):
t=3417 A0 deposit critical=power(7%) energy=100
t=3424 A1 deposit critical=power(6%) energy=100
t=3431 A0 process critical=power(5%) energy=100
t=3438 A1 process critical=power(4%) energy=100
t=3445 A0 deposit critical=power(3%) energy=100
t=3452 A1 deposit critical=power(2%) energy=100
t=3459 A0 process critical=power(1%) energy=100
t=3466 A1 process critical=power(0%) energy=100
t=3473 A0 deposit critical=power(0%) energy=100
t=3480 A1 deposit critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-350 log_steps=39 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 9, 'deposit': 8} bin_action_starts=33 | per-agent A0:20 A1:19
t=350-700 log_steps=39 {'process': 15, 'deposit': 14, 'gather': 8, 'noop': 2} bin_action_starts=27 | per-agent A0:19 A1:20
t=700-1050 log_steps=37 {'deposit': 10, 'gather': 16, 'noop': 3, 'process': 8} bin_action_starts=32 | per-agent A0:19 A1:18
t=1050-1400 log_steps=43 {'noop': 3, 'process': 16, 'deposit': 16, 'gather': 8} bin_action_starts=29 | per-agent A0:21 A1:22
t=1400-1750 log_steps=38 {'gather': 16, 'noop': 4, 'process': 10, 'deposit': 8} bin_action_starts=33 | per-agent A0:19 A1:19
t=1750-2100 log_steps=39 {'deposit': 15, 'process': 14, 'gather': 8, 'noop': 2} bin_action_starts=26 | per-agent A0:20 A1:19
t=2100-2450 log_steps=36 {'deposit': 9, 'gather': 16, 'noop': 3, 'process': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=2450-2800 log_steps=43 {'noop': 3, 'process': 16, 'deposit': 16, 'gather': 8} bin_action_starts=29 | per-agent A0:21 A1:22
t=2800-3150 log_steps=36 {'gather': 16, 'noop': 4, 'process': 8, 'deposit': 8} bin_action_starts=31 | per-agent A0:18 A1:18
t=3150-3500 log_steps=42 {'process': 16, 'deposit': 16, 'gather': 8, 'noop': 2} bin_action_starts=30 | per-agent A0:21 A1:21
t=0-3500 critical-lane priority flips per 1000 ticks: 0:5 1000:5 3000:2
t=0-3500 gathers in a zone not serving the critical lane at dispatch: 12/120

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(67%) energy=100
t=8 A1 move_to critical=thermal(66%) energy=100
t=15 A0 gather critical=thermal(65%) energy=88
t=22 A1 gather critical=thermal(65%) energy=88
t=29 A0 gather critical=thermal(64%) energy=88
t=36 A1 gather critical=thermal(64%) energy=88
t=43 A0 gather critical=thermal(63%) energy=87
t=50 A1 gather critical=thermal(63%) energy=87
t=57 A0 gather critical=thermal(62%) energy=86
t=64 A1 gather critical=thermal(62%) energy=86
t=99 A0 noop critical=thermal(59%) energy=91
t=106 A1 noop critical=thermal(58%) energy=91
t=113 A0 process critical=thermal(58%) energy=100
t=120 A1 process critical=thermal(57%) energy=100
t=127 A0 deposit critical=thermal(57%) energy=100
t=134 A1 deposit critical=biofilter(62%) energy=100
t=141 A0 process critical=biofilter(61%) energy=100
t=148 A1 process critical=biofilter(61%) energy=100
t=155 A0 deposit critical=biofilter(61%) energy=100
t=162 A1 deposit critical=biofilter(61%) energy=100
t=169 A0 process critical=biofilter(60%) energy=100
t=176 A1 process critical=biofilter(60%) energy=100
t=183 A0 deposit critical=power(59%) energy=100
t=190 A1 deposit critical=power(58%) energy=100
t=197 A0 process critical=power(57%) energy=100
t=204 A1 process critical=power(57%) energy=100
t=211 A0 deposit critical=power(56%) energy=100
t=218 A1 deposit critical=power(55%) energy=100
t=239 A0 gather critical=power(52%) energy=86
t=246 A1 gather critical=power(51%) energy=86
t=253 A0 gather critical=power(50%) energy=86
t=260 A1 gather critical=power(49%) energy=86
t=267 A0 gather critical=power(48%) energy=86
t=274 A1 gather critical=power(47%) energy=86
t=281 A0 gather critical=power(46%) energy=85
t=288 A1 gather critical=power(46%) energy=85
t=330 A0 noop critical=power(40%) energy=93
t=337 A1 noop critical=power(39%) energy=93
t=344 A0 process critical=power(38%) energy=100
t=351 A1 process critical=power(37%) energy=100
t=358 A0 deposit critical=power(36%) energy=100
t=365 A1 deposit critical=power(45%) energy=100
t=372 A0 process critical=biofilter(53%) energy=100
t=379 A1 process critical=biofilter(53%) energy=100
t=386 A0 deposit critical=biofilter(52%) energy=100
t=393 A1 deposit critical=biofilter(52%) energy=100
t=400 A0 process critical=biofilter(52%) energy=100
t=407 A1 process critical=biofilter(52%) energy=100
t=414 A0 deposit critical=biofilter(51%) energy=100
t=421 A1 deposit critical=biofilter(51%) energy=100
t=428 A0 process critical=biofilter(51%) energy=100
t=435 A1 process critical=biofilter(51%) energy=100
t=442 A0 deposit critical=biofilter(50%) energy=100
t=449 A1 deposit critical=biofilter(50%) energy=100
t=477 A0 gather critical=biofilter(49%) energy=81
t=484 A1 gather critical=biofilter(49%) energy=81
t=491 A0 gather critical=biofilter(49%) energy=80
t=498 A1 gather critical=biofilter(48%) energy=80
t=505 A0 gather critical=biofilter(48%) energy=80
t=512 A1 gather critical=biofilter(48%) energy=80
t=519 A0 gather critical=biofilter(48%) energy=79
t=526 A1 gather critical=biofilter(47%) energy=79
t=589 A0 noop critical=biofilter(45%) energy=96
t=596 A1 noop critical=biofilter(45%) energy=96
t=603 A0 process critical=biofilter(44%) energy=100
t=610 A1 process critical=biofilter(44%) energy=100
t=617 A0 deposit critical=biofilter(44%) energy=100
t=624 A1 deposit critical=biofilter(50%) energy=100
t=631 A0 process critical=biofilter(57%) energy=100
t=638 A1 process critical=biofilter(57%) energy=100
t=645 A0 deposit critical=biofilter(56%) energy=100
t=652 A1 deposit critical=thermal(61%) energy=100
t=659 A0 process critical=thermal(61%) energy=100
t=666 A1 process critical=thermal(60%) energy=100
t=673 A0 deposit critical=thermal(59%) energy=100
t=680 A1 deposit critical=thermal(59%) energy=100
t=687 A0 process critical=thermal(58%) energy=100
t=694 A1 process critical=thermal(58%) energy=100
t=701 A0 deposit critical=thermal(57%) energy=100
t=708 A1 deposit critical=thermal(57%) energy=100
t=729 A0 gather critical=thermal(55%) energy=88
t=736 A1 gather critical=thermal(54%) energy=88
t=743 A0 gather critical=thermal(54%) energy=88
t=750 A1 gather critical=thermal(53%) energy=88
t=757 A0 gather critical=thermal(53%) energy=87
t=764 A1 gather critical=thermal(52%) energy=87
t=771 A0 gather critical=thermal(52%) energy=86
t=778 A1 gather critical=thermal(51%) energy=86
t=813 A0 noop critical=thermal(48%) energy=91
t=820 A1 noop critical=thermal(48%) energy=91
t=827 A0 process critical=thermal(47%) energy=100
t=834 A1 process critical=thermal(47%) energy=100
t=841 A0 deposit critical=thermal(46%) energy=100
t=848 A1 deposit critical=power(48%) energy=100
t=855 A0 process critical=power(47%) energy=100
t=862 A1 process critical=power(46%) energy=100
t=869 A0 deposit critical=power(45%) energy=100
t=876 A1 deposit critical=power(44%) energy=100
t=883 A0 process critical=power(43%) energy=100
t=890 A1 process critical=power(42%) energy=100
t=897 A0 deposit critical=power(41%) energy=100
t=904 A1 deposit critical=power(40%) energy=100
t=911 A0 process critical=power(39%) energy=100
t=918 A1 process critical=power(38%) energy=100
t=925 A0 deposit critical=power(38%) energy=100
t=932 A1 deposit critical=power(37%) energy=100
t=953 A0 gather critical=power(34%) energy=86
t=960 A1 gather critical=power(33%) energy=86
t=967 A0 gather critical=power(32%) energy=86
t=974 A1 gather critical=power(31%) energy=86
t=981 A0 gather critical=power(30%) energy=86
t=988 A1 gather critical=power(29%) energy=86
t=995 A0 gather critical=power(28%) energy=85
t=1002 A1 gather critical=power(27%) energy=85
t=1044 A0 noop critical=power(22%) energy=93
t=1051 A1 noop critical=power(21%) energy=93
t=1058 A0 process critical=power(20%) energy=100
t=1065 A1 process critical=power(19%) energy=100
t=1072 A0 deposit critical=power(18%) energy=100
t=1079 A1 deposit critical=power(27%) energy=100
t=1086 A0 process critical=power(36%) energy=100
t=1093 A1 process critical=power(36%) energy=100
t=1100 A0 deposit critical=power(35%) energy=100
t=1107 A1 deposit critical=power(44%) energy=100
t=1114 A0 process critical=power(53%) energy=100
t=1121 A1 process critical=power(52%) energy=100
t=1128 A0 deposit critical=power(51%) energy=100
t=1135 A1 deposit critical=thermal(53%) energy=100
t=1142 A0 process critical=thermal(52%) energy=100
t=1149 A1 process critical=thermal(51%) energy=100
t=1156 A0 deposit critical=thermal(51%) energy=100
t=1163 A1 deposit critical=thermal(50%) energy=100
t=1184 A0 gather critical=thermal(49%) energy=88
t=1191 A1 gather critical=thermal(48%) energy=88
t=1198 A0 gather critical=thermal(47%) energy=88
t=1205 A1 gather critical=thermal(47%) energy=88
t=1212 A0 gather critical=thermal(46%) energy=87
t=1219 A1 gather critical=thermal(46%) energy=87
t=1226 A0 gather critical=thermal(45%) energy=86
t=1233 A1 gather critical=thermal(45%) energy=86
t=1268 A0 noop critical=thermal(42%) energy=91
t=1275 A1 noop critical=thermal(41%) energy=91
t=1282 A0 process critical=thermal(41%) energy=100
t=1289 A1 process critical=thermal(40%) energy=100
t=1296 A0 deposit critical=thermal(40%) energy=100
t=1303 A1 deposit critical=thermal(46%) energy=100
t=1310 A0 process critical=thermal(49%) energy=100
t=1317 A1 process critical=thermal(48%) energy=100
t=1324 A0 deposit critical=thermal(47%) energy=100
t=1331 A1 deposit critical=thermal(50%) energy=100
t=1338 A0 process critical=thermal(53%) energy=100
t=1345 A1 process critical=thermal(52%) energy=100
t=1352 A0 deposit critical=thermal(52%) energy=100
t=1359 A1 deposit critical=thermal(55%) energy=100
t=1366 A0 process critical=thermal(57%) energy=100
t=1373 A1 process critical=thermal(57%) energy=100
t=1380 A0 deposit critical=thermal(56%) energy=100
t=1387 A1 deposit critical=power(57%) energy=100
t=1408 A0 gather critical=power(54%) energy=86
t=1415 A1 gather critical=power(53%) energy=86
t=1422 A0 gather critical=power(52%) energy=86
t=1429 A1 gather critical=power(51%) energy=86
t=1436 A0 gather critical=power(51%) energy=86
t=1443 A1 gather critical=power(50%) energy=86
t=1450 A0 gather critical=power(49%) energy=85
t=1457 A1 gather critical=power(48%) energy=85
t=1499 A0 noop critical=power(42%) energy=93
t=1506 A1 noop critical=power(41%) energy=93
t=1513 A0 process critical=power(40%) energy=100
t=1520 A1 process critical=power(39%) energy=100
t=1527 A0 deposit critical=power(39%) energy=100
t=1534 A1 deposit critical=power(48%) energy=100
t=1541 A0 process critical=thermal(50%) energy=100
t=1548 A1 process critical=thermal(49%) energy=100
t=1555 A0 deposit critical=thermal(49%) energy=100
t=1562 A1 deposit critical=thermal(48%) energy=100
t=1569 A0 process critical=thermal(48%) energy=100
t=1576 A1 process critical=thermal(47%) energy=100
t=1583 A0 deposit critical=thermal(47%) energy=100
t=1590 A1 deposit critical=thermal(46%) energy=100
t=1597 A0 process critical=thermal(46%) energy=100
t=1604 A1 process critical=thermal(45%) energy=100
t=1611 A0 deposit critical=thermal(44%) energy=100
t=1618 A1 deposit critical=thermal(44%) energy=100
t=1639 A0 gather critical=thermal(42%) energy=88
t=1646 A1 gather critical=thermal(42%) energy=88
t=1653 A0 gather critical=thermal(41%) energy=88
t=1660 A1 gather critical=thermal(41%) energy=88
t=1667 A0 gather critical=thermal(40%) energy=87
t=1674 A1 gather critical=thermal(39%) energy=87
t=1681 A0 gather critical=thermal(39%) energy=86
t=1688 A1 gather critical=thermal(38%) energy=86
t=1723 A0 noop critical=thermal(35%) energy=91
t=1730 A1 noop critical=thermal(35%) energy=91
t=1737 A0 process critical=thermal(34%) energy=100
t=1744 A1 process critical=thermal(34%) energy=100
t=1751 A0 deposit critical=thermal(33%) energy=100
t=1758 A1 deposit critical=thermal(39%) energy=100
t=1765 A0 process critical=thermal(42%) energy=100
t=1772 A1 process critical=thermal(42%) energy=100
t=1779 A0 deposit critical=thermal(41%) energy=100
t=1786 A1 deposit critical=thermal(44%) energy=100
t=1793 A0 process critical=thermal(47%) energy=100
t=1800 A1 process critical=thermal(46%) energy=100
t=1807 A0 deposit critical=thermal(45%) energy=100
t=1814 A1 deposit critical=thermal(48%) energy=100
t=1821 A0 process critical=thermal(51%) energy=100
t=1828 A1 process critical=thermal(50%) energy=100
t=1835 A0 deposit critical=thermal(50%) energy=100
t=1842 A1 deposit critical=biofilter(52%) energy=100
t=1870 A0 gather critical=biofilter(51%) energy=81
t=1877 A1 gather critical=biofilter(51%) energy=81
t=1884 A0 gather critical=biofilter(51%) energy=80
t=1891 A1 gather critical=biofilter(50%) energy=80
t=1898 A0 gather critical=power(50%) energy=80
t=1905 A1 gather critical=power(49%) energy=80
t=1912 A0 gather critical=power(48%) energy=79
t=1919 A1 gather critical=power(47%) energy=79
t=1982 A0 noop critical=power(39%) energy=96
t=1989 A1 noop critical=power(38%) energy=96
t=1996 A0 process critical=power(37%) energy=100
t=2003 A1 process critical=power(36%) energy=100
t=2010 A0 deposit critical=power(35%) energy=100
t=2017 A1 deposit critical=power(34%) energy=100
t=2024 A0 process critical=power(33%) energy=100
t=2031 A1 process critical=power(32%) energy=100
t=2038 A0 deposit critical=power(32%) energy=100
t=2045 A1 deposit critical=power(31%) energy=100
t=2052 A0 process critical=power(30%) energy=100
t=2059 A1 process critical=power(29%) energy=100
t=2066 A0 deposit critical=power(28%) energy=100
t=2073 A1 deposit critical=power(27%) energy=100
t=2080 A0 process critical=power(26%) energy=100
t=2087 A1 process critical=power(25%) energy=100
t=2094 A0 deposit critical=power(24%) energy=100
t=2101 A1 deposit critical=power(23%) energy=100
t=2122 A0 gather critical=power(21%) energy=86
t=2129 A1 gather critical=power(20%) energy=86
t=2136 A0 gather critical=power(19%) energy=86
t=2143 A1 gather critical=power(18%) energy=86
t=2150 A0 gather critical=power(17%) energy=86
t=2157 A1 gather critical=power(16%) energy=86
t=2164 A0 gather critical=power(15%) energy=85
t=2171 A1 gather critical=power(14%) energy=85
t=2213 A0 noop critical=power(9%) energy=93
t=2220 A1 noop critical=power(8%) energy=93
t=2227 A0 process critical=power(7%) energy=100
t=2234 A1 process critical=power(6%) energy=100
t=2241 A0 deposit critical=power(5%) energy=100
t=2248 A1 deposit critical=power(14%) energy=100
t=2255 A0 process critical=power(23%) energy=100
t=2262 A1 process critical=power(22%) energy=100
t=2269 A0 deposit critical=power(21%) energy=100
t=2276 A1 deposit critical=power(30%) energy=100
t=2283 A0 process critical=power(33%) energy=100
t=2290 A1 process critical=power(32%) energy=100
t=2297 A0 deposit critical=power(31%) energy=100
t=2304 A1 deposit critical=power(33%) energy=100
t=2311 A0 process critical=power(36%) energy=100
t=2318 A1 process critical=power(35%) energy=100
t=2325 A0 deposit critical=power(34%) energy=100
t=2332 A1 deposit critical=power(36%) energy=100
t=2353 A0 gather critical=power(37%) energy=86
t=2360 A1 gather critical=power(36%) energy=86
t=2367 A0 gather critical=power(35%) energy=86
t=2374 A1 gather critical=power(34%) energy=86
t=2381 A0 gather critical=power(33%) energy=86
t=2388 A1 gather critical=power(32%) energy=86
t=2395 A0 gather critical=power(31%) energy=85
t=2402 A1 gather critical=power(30%) energy=85
t=2444 A0 noop critical=power(25%) energy=93
t=2451 A1 noop critical=power(24%) energy=93
t=2458 A0 process critical=power(23%) energy=100
t=2465 A1 process critical=power(22%) energy=100
t=2472 A0 deposit critical=power(21%) energy=100
t=2479 A1 deposit critical=power(27%) energy=100
t=2486 A0 process critical=power(29%) energy=100
t=2493 A1 process critical=power(28%) energy=100
t=2500 A0 deposit critical=power(28%) energy=100
t=2507 A1 deposit critical=power(30%) energy=100
t=2514 A0 process critical=power(32%) energy=100
t=2521 A1 process critical=power(31%) energy=100
t=2528 A0 deposit critical=power(31%) energy=100
t=2535 A1 deposit critical=power(33%) energy=100
t=2542 A0 process critical=power(35%) energy=100
t=2549 A1 process critical=power(34%) energy=100
t=2556 A0 deposit critical=power(34%) energy=100
t=2563 A1 deposit critical=power(36%) energy=100
t=2584 A0 gather critical=power(37%) energy=88
t=2591 A1 gather critical=power(36%) energy=88
t=2598 A0 gather critical=power(35%) energy=88
t=2605 A1 gather critical=power(34%) energy=88
t=2612 A0 gather critical=power(33%) energy=87
t=2619 A1 gather critical=power(32%) energy=87
t=2626 A0 gather critical=power(31%) energy=86
t=2633 A1 gather critical=power(30%) energy=86
t=2668 A0 noop critical=power(26%) energy=91
t=2675 A1 noop critical=power(25%) energy=91
t=2682 A0 process critical=power(24%) energy=100
t=2689 A1 process critical=power(23%) energy=100
t=2696 A0 deposit critical=power(22%) energy=100
t=2703 A1 deposit critical=power(21%) energy=100
t=2710 A0 process critical=power(20%) energy=100
t=2717 A1 process critical=power(19%) energy=100
t=2724 A0 deposit critical=power(18%) energy=100
t=2731 A1 deposit critical=power(17%) energy=100
t=2738 A0 process critical=power(16%) energy=100
t=2745 A1 process critical=power(15%) energy=100
t=2752 A0 deposit critical=power(15%) energy=100
t=2759 A1 deposit critical=power(14%) energy=100
t=2766 A0 process critical=power(13%) energy=100
t=2773 A1 process critical=power(12%) energy=100
t=2780 A0 deposit critical=power(11%) energy=100
t=2787 A1 deposit critical=power(10%) energy=100
t=2808 A0 gather critical=power(7%) energy=86
t=2815 A1 gather critical=power(6%) energy=86
t=2822 A0 gather critical=power(5%) energy=86
t=2829 A1 gather critical=power(4%) energy=86
t=2836 A0 gather critical=power(3%) energy=86
t=2843 A1 gather critical=power(3%) energy=86
t=2850 A0 gather critical=power(2%) energy=85
t=2857 A1 gather critical=power(1%) energy=85
t=2899 A0 noop critical=power(0%) energy=93
t=2906 A1 noop critical=power(0%) energy=93
t=2913 A0 process critical=power(0%) energy=100
t=2920 A1 process critical=power(0%) energy=100
t=2934 A0 deposit critical=power(0%) energy=100
t=2941 A1 deposit critical=power(9%) energy=100
t=2948 A0 process critical=power(15%) energy=100
t=2955 A1 process critical=power(14%) energy=100
t=2962 A0 deposit critical=power(13%) energy=100
t=2969 A1 deposit critical=power(15%) energy=100
t=2976 A0 process critical=power(18%) energy=100
t=2983 A1 process critical=power(17%) energy=100
t=2990 A0 deposit critical=power(16%) energy=100
t=2997 A1 deposit critical=power(18%) energy=100
t=3004 A0 process critical=power(21%) energy=100
t=3011 A1 process critical=power(20%) energy=100
t=3018 A0 deposit critical=power(19%) energy=100
t=3025 A1 deposit critical=power(21%) energy=100
t=3046 A0 gather critical=power(22%) energy=86
t=3053 A1 gather critical=power(21%) energy=86
t=3060 A0 gather critical=power(20%) energy=86
t=3067 A1 gather critical=power(19%) energy=86
t=3074 A0 gather critical=power(18%) energy=86
t=3081 A1 gather critical=power(17%) energy=86
t=3088 A0 gather critical=power(16%) energy=85
t=3095 A1 gather critical=power(16%) energy=85
t=3137 A0 noop critical=power(10%) energy=93
t=3144 A1 noop critical=power(9%) energy=93
t=3151 A0 process critical=power(8%) energy=100
t=3158 A1 process critical=power(7%) energy=100
t=3165 A0 deposit critical=power(6%) energy=100
t=3172 A1 deposit critical=power(15%) energy=100
t=3179 A0 process critical=power(18%) energy=100
t=3186 A1 process critical=power(17%) energy=100
t=3193 A0 deposit critical=power(16%) energy=100
t=3200 A1 deposit critical=power(18%) energy=100
t=3207 A0 process critical=thermal(20%) energy=100
t=3214 A1 process critical=thermal(20%) energy=100
t=3221 A0 deposit critical=thermal(19%) energy=100
t=3228 A1 deposit critical=thermal(18%) energy=100
t=3235 A0 process critical=thermal(18%) energy=100
t=3242 A1 process critical=thermal(17%) energy=100
t=3249 A0 deposit critical=thermal(17%) energy=100
t=3256 A1 deposit critical=thermal(16%) energy=100
t=3277 A0 gather critical=thermal(15%) energy=88
t=3284 A1 gather critical=thermal(14%) energy=88
t=3291 A0 gather critical=thermal(13%) energy=88
t=3298 A1 gather critical=thermal(13%) energy=88
t=3305 A0 gather critical=thermal(12%) energy=87
t=3312 A1 gather critical=thermal(12%) energy=87
t=3319 A0 gather critical=thermal(11%) energy=86
t=3326 A1 gather critical=thermal(11%) energy=86
t=3361 A0 noop critical=thermal(8%) energy=91
t=3368 A1 noop critical=thermal(7%) energy=91
t=3375 A0 process critical=thermal(7%) energy=100
t=3382 A1 process critical=thermal(6%) energy=100
t=3389 A0 deposit critical=thermal(6%) energy=100
t=3396 A1 deposit critical=power(9%) energy=100
t=3403 A0 process critical=power(8%) energy=100
t=3410 A1 process critical=power(8%) energy=100
t=3417 A0 deposit critical=power(7%) energy=100
t=3424 A1 deposit critical=power(6%) energy=100
t=3431 A0 process critical=power(5%) energy=100
t=3438 A1 process critical=power(4%) energy=100
t=3445 A0 deposit critical=power(3%) energy=100
t=3452 A1 deposit critical=power(2%) energy=100
t=3459 A0 process critical=power(1%) energy=100
t=3466 A1 process critical=power(0%) energy=100
t=3473 A0 deposit critical=power(0%) energy=100
t=3480 A1 deposit critical=power(0%) energy=100
