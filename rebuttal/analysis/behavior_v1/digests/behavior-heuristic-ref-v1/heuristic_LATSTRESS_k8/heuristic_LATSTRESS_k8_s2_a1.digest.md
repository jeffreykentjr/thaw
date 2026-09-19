## H. HEADER
t=0-3371 unit_id=behavior-heuristic-ref-v1/heuristic_LATSTRESS_k8/s2_a1 controller=heuristic condition=heuristic_LATSTRESS_k8 config=latstress_1x arm=k8 K=8 jitter_cv=0.0 seed=2
t=0-3371 outcome=loss survival=3371/3500 realized_gap=8.73 cv=0.45 dispatches=387 log_steps=337 deposits(bin)=102
t=0-3371 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3371 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-3371 digest_version=1.1 est_tokens=6361 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=350 10% T=22 P=26 B=14 (OBS t=505) I=100.0
t=700 20% T=22 P=26 B=14 (OBS t=505) I=100.0
t=1050 30% T=15 P=10 B=25 (OBS t=1001) I=100.0
t=1400 40% T=12 P=14 B=19 (OBS t=1505) I=100.0
t=1750 50% T=12 P=14 B=19 (OBS t=1505) I=100.0
t=2100 60% T=8 P=14 B=14 (OBS t=2001) I=100.0
t=2450 70% T=9 P=5 B=8 (OBS t=2505) I=86.8
t=2800 80% T=6 P=0 B=3 (OBS t=3001) I=82.1
t=3150 90% T=6 P=0 B=3 (OBS t=3001) I=57.4
t=1065 power first <= 25% (controller critical= readout)
t=1169 power first <= 10% (controller critical= readout)
t=1849 thermal first <= 25% (controller critical= readout)
t=2361 power first <= 0% (controller critical= readout)
t=3017 biofilter first <= 25% (controller critical= readout)
t=3017 biofilter first <= 10% (controller critical= readout)
t=3249 thermal first <= 10% (controller critical= readout)
t=3249 thermal first <= 0% (controller critical= readout)
t=2363 integrity first < 100 (99.85)
t=3371 integrity floor 0.00
t=3371 DEATH killing lane (last critical readout): thermal (0% at t=3369)

## T. TRIP/CYCLE TABLE
t=3-259 A0.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=135-162,t=167-194,t=199-226,t=231-258)
t=259-515 A0.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=391-418,t=423-450,t=455-482,t=487-514)
t=515-795 A0.C3 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=671-698,t=703-730,t=735-762,t=767-794)
t=795-1051 A0.C4 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=927-954,t=959-986,t=991-1018,t=1023-1050)
t=1051-1307 A0.C5 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=1183-1210,t=1215-1242,t=1247-1274,t=1279-1306)
t=1307-1563 A0.C6 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=1439-1466,t=1471-1498,t=1503-1530,t=1535-1562)
t=1563-1819 A0.C7 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=1695-1722,t=1727-1754,t=1759-1786,t=1791-1818)
t=1819-2075 A0.C8 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=1951-1978,t=1983-2010,t=2015-2042,t=2047-2074)
t=2075-2331 A0.C9 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=2207-2234,t=2239-2266,t=2271-2298,t=2303-2330)
t=2331-2595 A0.C10 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 118t in 5 spans (long: t=2503-2530,t=2535-2562,t=2567-2594)
t=2595-2851 A0.C11 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=2727-2754,t=2759-2786,t=2791-2818,t=2823-2850)
t=2851-3115 A0.C12 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 118t in 5 spans (long: t=3023-3050,t=3055-3082,t=3087-3114)
t=3115-3374 A0.C13 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x3 | idle 91t in 4 spans (long: t=3271-3298,t=3303-3330)
t=0-3371 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 24, 'P': 20, 'B/T': 8} mean_cycle=259t idle=1567t (46.5%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 52, 'noop': 13, 'process': 52, 'deposit': 51}
t=11-267 A1.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=143-170,t=175-202,t=207-234,t=239-266)
t=267-523 A1.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=399-426,t=431-458,t=463-490,t=495-522)
t=523-803 A1.C3 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=679-706,t=711-738,t=743-770,t=775-802)
t=803-1059 A1.C4 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=935-962,t=967-994,t=999-1026,t=1031-1058)
t=1059-1315 A1.C5 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=1191-1218,t=1223-1250,t=1255-1282,t=1287-1314)
t=1315-1571 A1.C6 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=1447-1474,t=1479-1506,t=1511-1538,t=1543-1570)
t=1571-1827 A1.C7 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=1703-1730,t=1735-1762,t=1767-1794,t=1799-1826)
t=1827-2083 A1.C8 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=1959-1986,t=1991-2018,t=2023-2050,t=2055-2082)
t=2083-2339 A1.C9 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=2215-2242,t=2247-2274,t=2279-2306,t=2311-2338)
t=2339-2603 A1.C10 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 119t in 5 spans (long: t=2511-2538,t=2543-2570,t=2575-2602)
t=2603-2859 A1.C11 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 124t in 5 spans (long: t=2735-2762,t=2767-2794,t=2799-2826,t=2831-2858)
t=2859-3123 A1.C12 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 119t in 5 spans (long: t=3031-3058,t=3063-3090,t=3095-3122)
t=3123-3374 A1.C13 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x3 | deposit x3 | idle 66t in 3 spans (long: t=3279-3306)
t=0-3371 A1 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 24, 'P': 20, 'B/T': 8} mean_cycle=259t idle=1553t (46.1%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 52, 'noop': 13, 'process': 51, 'deposit': 51}

## E. EVENT LOG
t=2361 E.1 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=2363-2481 E.2 integrity 100.0->82.1 (declining)
t=2837-3001 E.3 integrity 82.1->57.4 (declining)
t=3249 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=3250-3371 E.5 integrity 57.4->0.0 (declining)
t=3374 E.6 end of metrics log outcome=loss
t=3249-3371 TERMINAL SEGMENT (last 15 logged steps):
t=3249 A0 noop critical=thermal(0%) energy=96
t=3257 A1 noop critical=thermal(0%) energy=91
t=3265 A0 process critical=thermal(0%) energy=99
t=3273 A1 process critical=thermal(0%) energy=94
t=3281 A0 deposit critical=thermal(0%) energy=100
t=3289 A1 deposit critical=thermal(0%) energy=97
t=3297 A0 process critical=thermal(0%) energy=100
t=3305 A1 process critical=thermal(0%) energy=100
t=3313 A0 deposit critical=thermal(0%) energy=100
t=3321 A1 deposit critical=thermal(0%) energy=100
t=3329 A0 process critical=thermal(0%) energy=100
t=3337 A1 process critical=thermal(0%) energy=100
t=3353 A0 deposit critical=thermal(0%) energy=100
t=3361 A1 deposit critical=thermal(0%) energy=100
t=3369 A0 process critical=thermal(0%) energy=100

## C. CONTROLLER TURN USE
t=0-350 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=350-700 log_steps=33 {'noop': 4, 'process': 11, 'deposit': 10, 'gather': 8} bin_action_starts=23 | per-agent A0:17 A1:16
t=700-1050 log_steps=37 {'process': 13, 'deposit': 14, 'gather': 8, 'noop': 2} bin_action_starts=25 | per-agent A0:18 A1:19
t=1050-1400 log_steps=34 {'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=31 | per-agent A0:17 A1:17
t=1400-1750 log_steps=36 {'noop': 4, 'process': 12, 'deposit': 12, 'gather': 8} bin_action_starts=24 | per-agent A0:18 A1:18
t=1750-2100 log_steps=36 {'process': 12, 'deposit': 12, 'gather': 10, 'noop': 2} bin_action_starts=28 | per-agent A0:18 A1:18
t=2100-2450 log_steps=34 {'gather': 14, 'noop': 4, 'process': 8, 'deposit': 8} bin_action_starts=28 | per-agent A0:17 A1:17
t=2450-2800 log_steps=36 {'process': 14, 'deposit': 12, 'gather': 8, 'noop': 2} bin_action_starts=26 | per-agent A0:18 A1:18
t=2800-3150 log_steps=35 {'deposit': 12, 'process': 10, 'gather': 11, 'noop': 2} bin_action_starts=27 | per-agent A0:18 A1:17
t=3150-3500 log_steps=20 {'gather': 5, 'noop': 2, 'process': 7, 'deposit': 6} bin_action_starts=14 | per-agent A0:10 A1:10
t=0-3371 critical-lane priority flips per 1000 ticks: 0:5 1000:3 2000:5 3000:2
t=0-3371 gathers in a zone not serving the critical lane at dispatch: 8/104

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(67%) energy=100
t=9 A1 move_to critical=thermal(66%) energy=100
t=17 A0 gather critical=thermal(65%) energy=88
t=25 A1 gather critical=thermal(65%) energy=88
t=33 A0 gather critical=thermal(64%) energy=88
t=41 A1 gather critical=thermal(63%) energy=88
t=49 A0 gather critical=thermal(63%) energy=87
t=57 A1 gather critical=thermal(62%) energy=87
t=65 A0 gather critical=thermal(61%) energy=86
t=73 A1 gather critical=thermal(61%) energy=86
t=113 A0 noop critical=thermal(58%) energy=94
t=121 A1 noop critical=thermal(57%) energy=94
t=129 A0 process critical=thermal(56%) energy=100
t=137 A1 process critical=thermal(56%) energy=100
t=145 A0 deposit critical=thermal(55%) energy=100
t=153 A1 deposit critical=biofilter(61%) energy=100
t=161 A0 process critical=biofilter(61%) energy=100
t=169 A1 process critical=biofilter(60%) energy=100
t=177 A0 deposit critical=power(60%) energy=100
t=185 A1 deposit critical=power(59%) energy=100
t=193 A0 process critical=power(58%) energy=100
t=201 A1 process critical=power(57%) energy=100
t=209 A0 deposit critical=power(56%) energy=100
t=217 A1 deposit critical=power(55%) energy=100
t=225 A0 process critical=power(54%) energy=100
t=233 A1 process critical=power(53%) energy=100
t=241 A0 deposit critical=power(52%) energy=100
t=249 A1 deposit critical=power(51%) energy=100
t=273 A0 gather critical=power(48%) energy=86
t=281 A1 gather critical=power(46%) energy=86
t=289 A0 gather critical=power(45%) energy=86
t=297 A1 gather critical=power(44%) energy=86
t=305 A0 gather critical=power(43%) energy=86
t=313 A1 gather critical=power(42%) energy=86
t=321 A0 gather critical=power(41%) energy=85
t=329 A1 gather critical=power(40%) energy=85
t=369 A0 noop critical=power(35%) energy=90
t=377 A1 noop critical=power(34%) energy=90
t=385 A0 process critical=power(33%) energy=100
t=393 A1 process critical=power(32%) energy=100
t=401 A0 deposit critical=power(31%) energy=100
t=409 A1 deposit critical=power(40%) energy=100
t=417 A0 process critical=power(49%) energy=100
t=425 A1 process critical=power(48%) energy=100
t=433 A0 deposit critical=power(47%) energy=100
t=441 A1 deposit critical=biofilter(50%) energy=100
t=449 A0 process critical=biofilter(50%) energy=100
t=457 A1 process critical=biofilter(50%) energy=100
t=465 A0 deposit critical=biofilter(50%) energy=100
t=473 A1 deposit critical=biofilter(49%) energy=100
t=481 A0 process critical=biofilter(49%) energy=100
t=489 A1 process critical=biofilter(49%) energy=100
t=497 A0 deposit critical=biofilter(48%) energy=100
t=505 A1 deposit critical=biofilter(48%) energy=100
t=529 A0 gather critical=biofilter(47%) energy=81
t=537 A1 gather critical=biofilter(47%) energy=81
t=545 A0 gather critical=biofilter(47%) energy=80
t=553 A1 gather critical=biofilter(46%) energy=80
t=561 A0 gather critical=biofilter(46%) energy=80
t=569 A1 gather critical=biofilter(46%) energy=80
t=577 A0 gather critical=biofilter(45%) energy=79
t=585 A1 gather critical=biofilter(45%) energy=79
t=649 A0 noop critical=biofilter(43%) energy=96
t=657 A1 noop critical=biofilter(42%) energy=96
t=665 A0 process critical=biofilter(42%) energy=100
t=673 A1 process critical=biofilter(42%) energy=100
t=681 A0 deposit critical=biofilter(42%) energy=100
t=689 A1 deposit critical=biofilter(48%) energy=100
t=697 A0 process critical=biofilter(54%) energy=100
t=705 A1 process critical=biofilter(54%) energy=100
t=713 A0 deposit critical=biofilter(54%) energy=100
t=721 A1 deposit critical=thermal(56%) energy=100
t=729 A0 process critical=thermal(55%) energy=100
t=737 A1 process critical=thermal(54%) energy=100
t=745 A0 deposit critical=thermal(54%) energy=100
t=753 A1 deposit critical=thermal(53%) energy=100
t=761 A0 process critical=thermal(52%) energy=100
t=769 A1 process critical=thermal(52%) energy=100
t=777 A0 deposit critical=thermal(51%) energy=100
t=785 A1 deposit critical=thermal(51%) energy=100
t=809 A0 gather critical=thermal(49%) energy=88
t=817 A1 gather critical=thermal(48%) energy=88
t=825 A0 gather critical=thermal(47%) energy=88
t=833 A1 gather critical=thermal(47%) energy=88
t=841 A0 gather critical=thermal(46%) energy=87
t=849 A1 gather critical=thermal(45%) energy=87
t=857 A0 gather critical=thermal(45%) energy=86
t=865 A1 gather critical=thermal(44%) energy=86
t=905 A0 noop critical=thermal(41%) energy=94
t=913 A1 noop critical=thermal(40%) energy=94
t=921 A0 process critical=thermal(40%) energy=100
t=929 A1 process critical=thermal(39%) energy=100
t=937 A0 deposit critical=thermal(38%) energy=100
t=945 A1 deposit critical=power(39%) energy=100
t=953 A0 process critical=power(38%) energy=100
t=961 A1 process critical=power(37%) energy=100
t=969 A0 deposit critical=power(36%) energy=100
t=977 A1 deposit critical=power(35%) energy=100
t=985 A0 process critical=power(34%) energy=100
t=993 A1 process critical=power(33%) energy=100
t=1001 A0 deposit critical=power(32%) energy=100
t=1009 A1 deposit critical=power(31%) energy=100
t=1017 A0 process critical=power(30%) energy=100
t=1025 A1 process critical=power(29%) energy=100
t=1033 A0 deposit critical=power(28%) energy=100
t=1041 A1 deposit critical=power(27%) energy=100
t=1065 A0 gather critical=power(24%) energy=86
t=1073 A1 gather critical=power(23%) energy=86
t=1081 A0 gather critical=power(22%) energy=86
t=1089 A1 gather critical=power(20%) energy=86
t=1097 A0 gather critical=power(19%) energy=86
t=1105 A1 gather critical=power(18%) energy=86
t=1113 A0 gather critical=power(17%) energy=85
t=1121 A1 gather critical=power(16%) energy=85
t=1161 A0 noop critical=power(11%) energy=90
t=1169 A1 noop critical=power(10%) energy=90
t=1177 A0 process critical=power(9%) energy=100
t=1185 A1 process critical=power(8%) energy=100
t=1193 A0 deposit critical=power(7%) energy=100
t=1201 A1 deposit critical=power(16%) energy=100
t=1209 A0 process critical=power(25%) energy=100
t=1217 A1 process critical=power(24%) energy=100
t=1225 A0 deposit critical=power(23%) energy=100
t=1233 A1 deposit critical=power(32%) energy=100
t=1241 A0 process critical=power(41%) energy=100
t=1249 A1 process critical=power(39%) energy=100
t=1257 A0 deposit critical=power(38%) energy=100
t=1265 A1 deposit critical=thermal(42%) energy=100
t=1273 A0 process critical=thermal(41%) energy=100
t=1281 A1 process critical=thermal(41%) energy=100
t=1289 A0 deposit critical=thermal(40%) energy=100
t=1297 A1 deposit critical=thermal(40%) energy=100
t=1321 A0 gather critical=thermal(38%) energy=88
t=1329 A1 gather critical=thermal(37%) energy=88
t=1337 A0 gather critical=thermal(36%) energy=88
t=1345 A1 gather critical=thermal(36%) energy=88
t=1353 A0 gather critical=thermal(35%) energy=87
t=1361 A1 gather critical=thermal(34%) energy=87
t=1369 A0 gather critical=thermal(34%) energy=86
t=1377 A1 gather critical=thermal(33%) energy=86
t=1417 A0 noop critical=thermal(30%) energy=94
t=1425 A1 noop critical=thermal(29%) energy=94
t=1433 A0 process critical=thermal(29%) energy=100
t=1441 A1 process critical=thermal(28%) energy=100
t=1449 A0 deposit critical=thermal(27%) energy=100
t=1457 A1 deposit critical=thermal(33%) energy=100
t=1465 A0 process critical=thermal(36%) energy=100
t=1473 A1 process critical=thermal(35%) energy=100
t=1481 A0 deposit critical=thermal(35%) energy=100
t=1489 A1 deposit critical=thermal(38%) energy=100
t=1497 A0 process critical=thermal(40%) energy=100
t=1505 A1 process critical=thermal(40%) energy=100
t=1513 A0 deposit critical=thermal(39%) energy=100
t=1521 A1 deposit critical=thermal(42%) energy=100
t=1529 A0 process critical=power(43%) energy=100
t=1537 A1 process critical=power(42%) energy=100
t=1545 A0 deposit critical=power(41%) energy=100
t=1553 A1 deposit critical=power(40%) energy=100
t=1577 A0 gather critical=power(36%) energy=86
t=1585 A1 gather critical=power(35%) energy=86
t=1593 A0 gather critical=power(34%) energy=86
t=1601 A1 gather critical=power(33%) energy=86
t=1609 A0 gather critical=power(32%) energy=86
t=1617 A1 gather critical=power(31%) energy=86
t=1625 A0 gather critical=power(30%) energy=85
t=1633 A1 gather critical=power(29%) energy=85
t=1673 A0 noop critical=power(24%) energy=90
t=1681 A1 noop critical=power(23%) energy=90
t=1689 A0 process critical=power(22%) energy=100
t=1697 A1 process critical=power(21%) energy=100
t=1705 A0 deposit critical=power(20%) energy=100
t=1713 A1 deposit critical=power(29%) energy=100
t=1721 A0 process critical=thermal(36%) energy=100
t=1729 A1 process critical=thermal(35%) energy=100
t=1737 A0 deposit critical=thermal(34%) energy=100
t=1745 A1 deposit critical=thermal(34%) energy=100
t=1753 A0 process critical=thermal(33%) energy=100
t=1761 A1 process critical=thermal(32%) energy=100
t=1769 A0 deposit critical=thermal(32%) energy=100
t=1777 A1 deposit critical=thermal(31%) energy=100
t=1785 A0 process critical=thermal(31%) energy=100
t=1793 A1 process critical=thermal(30%) energy=100
t=1801 A0 deposit critical=thermal(29%) energy=100
t=1809 A1 deposit critical=thermal(29%) energy=100
t=1833 A0 gather critical=thermal(27%) energy=88
t=1841 A1 gather critical=thermal(26%) energy=88
t=1849 A0 gather critical=thermal(25%) energy=88
t=1857 A1 gather critical=thermal(25%) energy=88
t=1865 A0 gather critical=thermal(24%) energy=87
t=1873 A1 gather critical=thermal(23%) energy=87
t=1881 A0 gather critical=thermal(23%) energy=86
t=1889 A1 gather critical=thermal(22%) energy=86
t=1929 A0 noop critical=thermal(19%) energy=94
t=1937 A1 noop critical=thermal(18%) energy=94
t=1945 A0 process critical=thermal(18%) energy=100
t=1953 A1 process critical=thermal(17%) energy=100
t=1961 A0 deposit critical=thermal(16%) energy=100
t=1969 A1 deposit critical=thermal(22%) energy=100
t=1977 A0 process critical=thermal(25%) energy=100
t=1985 A1 process critical=thermal(25%) energy=100
t=1993 A0 deposit critical=thermal(24%) energy=100
t=2001 A1 deposit critical=thermal(27%) energy=100
t=2009 A0 process critical=thermal(29%) energy=100
t=2017 A1 process critical=thermal(29%) energy=100
t=2025 A0 deposit critical=thermal(28%) energy=100
t=2033 A1 deposit critical=thermal(31%) energy=100
t=2041 A0 process critical=thermal(33%) energy=100
t=2049 A1 process critical=thermal(33%) energy=100
t=2057 A0 deposit critical=thermal(32%) energy=100
t=2065 A1 deposit critical=thermal(35%) energy=100
t=2089 A0 gather critical=power(36%) energy=88
t=2097 A1 gather critical=power(35%) energy=88
t=2105 A0 gather critical=power(34%) energy=88
t=2113 A1 gather critical=power(33%) energy=88
t=2121 A0 gather critical=power(32%) energy=87
t=2129 A1 gather critical=power(31%) energy=87
t=2137 A0 gather critical=power(30%) energy=86
t=2145 A1 gather critical=power(29%) energy=86
t=2185 A0 noop critical=power(23%) energy=94
t=2193 A1 noop critical=power(22%) energy=94
t=2201 A0 process critical=power(21%) energy=100
t=2209 A1 process critical=power(20%) energy=100
t=2217 A0 deposit critical=power(19%) energy=100
t=2225 A1 deposit critical=power(18%) energy=100
t=2233 A0 process critical=power(17%) energy=100
t=2241 A1 process critical=power(16%) energy=100
t=2249 A0 deposit critical=power(15%) energy=100
t=2257 A1 deposit critical=power(14%) energy=100
t=2265 A0 process critical=power(13%) energy=100
t=2273 A1 process critical=power(12%) energy=100
t=2281 A0 deposit critical=power(11%) energy=100
t=2289 A1 deposit critical=power(10%) energy=100
t=2297 A0 process critical=power(9%) energy=100
t=2305 A1 process critical=power(8%) energy=100
t=2313 A0 deposit critical=power(7%) energy=100
t=2321 A1 deposit critical=power(5%) energy=100
t=2345 A0 gather critical=power(2%) energy=86
t=2353 A1 gather critical=power(1%) energy=86
t=2361 A0 gather critical=power(0%) energy=86
t=2369 A1 gather critical=power(0%) energy=86
t=2377 A0 gather critical=power(0%) energy=86
t=2385 A1 gather critical=power(0%) energy=86
t=2393 A0 gather critical=power(0%) energy=85
t=2401 A1 gather critical=power(0%) energy=85
t=2441 A0 noop critical=power(0%) energy=90
t=2449 A1 noop critical=power(0%) energy=90
t=2457 A0 process critical=power(0%) energy=100
t=2465 A1 process critical=power(0%) energy=100
t=2481 A0 deposit critical=power(0%) energy=100
t=2489 A1 deposit critical=power(9%) energy=100
t=2497 A0 process critical=power(18%) energy=100
t=2505 A1 process critical=power(17%) energy=100
t=2513 A0 deposit critical=power(16%) energy=100
t=2521 A1 deposit critical=power(25%) energy=100
t=2529 A0 process critical=biofilter(27%) energy=100
t=2537 A1 process critical=power(26%) energy=100
t=2545 A0 deposit critical=power(25%) energy=100
t=2553 A1 deposit critical=thermal(26%) energy=100
t=2561 A0 process critical=thermal(25%) energy=100
t=2569 A1 process critical=thermal(24%) energy=100
t=2577 A0 deposit critical=thermal(24%) energy=100
t=2585 A1 deposit critical=thermal(23%) energy=100
t=2609 A0 gather critical=thermal(21%) energy=88
t=2617 A1 gather critical=thermal(21%) energy=88
t=2625 A0 gather critical=thermal(20%) energy=88
t=2633 A1 gather critical=thermal(19%) energy=88
t=2641 A0 gather critical=thermal(19%) energy=87
t=2649 A1 gather critical=thermal(18%) energy=87
t=2657 A0 gather critical=thermal(17%) energy=86
t=2665 A1 gather critical=thermal(17%) energy=86
t=2705 A0 noop critical=thermal(14%) energy=94
t=2713 A1 noop critical=thermal(13%) energy=94
t=2721 A0 process critical=thermal(12%) energy=100
t=2729 A1 process critical=thermal(12%) energy=100
t=2737 A0 deposit critical=thermal(11%) energy=100
t=2745 A1 deposit critical=power(12%) energy=100
t=2753 A0 process critical=power(11%) energy=100
t=2761 A1 process critical=power(10%) energy=100
t=2769 A0 deposit critical=power(9%) energy=100
t=2777 A1 deposit critical=power(8%) energy=100
t=2785 A0 process critical=power(7%) energy=100
t=2793 A1 process critical=power(6%) energy=100
t=2801 A0 deposit critical=power(5%) energy=100
t=2809 A1 deposit critical=power(4%) energy=100
t=2817 A0 process critical=power(3%) energy=100
t=2825 A1 process critical=power(2%) energy=100
t=2833 A0 deposit critical=power(0%) energy=100
t=2841 A1 deposit critical=power(0%) energy=100
t=2865 A0 gather critical=power(0%) energy=86
t=2873 A1 gather critical=power(0%) energy=86
t=2881 A0 gather critical=power(0%) energy=86
t=2889 A1 gather critical=power(0%) energy=86
t=2897 A0 gather critical=power(0%) energy=86
t=2905 A1 gather critical=power(0%) energy=86
t=2913 A0 gather critical=power(0%) energy=85
t=2921 A1 gather critical=power(0%) energy=85
t=2961 A0 noop critical=power(0%) energy=90
t=2969 A1 noop critical=power(0%) energy=90
t=2977 A0 process critical=power(0%) energy=100
t=2985 A1 process critical=power(0%) energy=100
t=3001 A0 deposit critical=power(0%) energy=100
t=3009 A1 deposit critical=power(9%) energy=100
t=3017 A0 process critical=biofilter(9%) energy=100
t=3025 A1 process critical=biofilter(9%) energy=100
t=3033 A0 deposit critical=biofilter(8%) energy=100
t=3041 A1 deposit critical=biofilter(8%) energy=100
t=3049 A0 process critical=biofilter(8%) energy=100
t=3057 A1 process critical=biofilter(8%) energy=100
t=3065 A0 deposit critical=biofilter(7%) energy=100
t=3073 A1 deposit critical=biofilter(7%) energy=100
t=3081 A0 process critical=biofilter(7%) energy=100
t=3089 A1 process critical=biofilter(6%) energy=100
t=3097 A0 deposit critical=biofilter(6%) energy=100
t=3105 A1 deposit critical=biofilter(6%) energy=100
t=3129 A0 gather critical=biofilter(5%) energy=81
t=3137 A1 gather critical=biofilter(5%) energy=81
t=3145 A0 gather critical=biofilter(4%) energy=80
t=3153 A1 gather critical=biofilter(4%) energy=80
t=3161 A0 gather critical=biofilter(4%) energy=80
t=3169 A1 gather critical=biofilter(3%) energy=80
t=3177 A0 gather critical=biofilter(3%) energy=79
t=3185 A1 gather critical=biofilter(3%) energy=79
t=3249 A0 noop critical=thermal(0%) energy=96
t=3257 A1 noop critical=thermal(0%) energy=91
t=3265 A0 process critical=thermal(0%) energy=99
t=3273 A1 process critical=thermal(0%) energy=94
t=3281 A0 deposit critical=thermal(0%) energy=100
t=3289 A1 deposit critical=thermal(0%) energy=97
t=3297 A0 process critical=thermal(0%) energy=100
t=3305 A1 process critical=thermal(0%) energy=100
t=3313 A0 deposit critical=thermal(0%) energy=100
t=3321 A1 deposit critical=thermal(0%) energy=100
t=3329 A0 process critical=thermal(0%) energy=100
t=3337 A1 process critical=thermal(0%) energy=100
t=3353 A0 deposit critical=thermal(0%) energy=100
t=3361 A1 deposit critical=thermal(0%) energy=100
t=3369 A0 process critical=thermal(0%) energy=100
