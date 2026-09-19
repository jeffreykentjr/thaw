## H. HEADER
t=0-1824 unit_id=behavior-heuristic-ref-v1/heuristic_LATSTRESS_k13/s3_a1 controller=heuristic condition=heuristic_LATSTRESS_k13 config=latstress_1x arm=k13 K=13 jitter_cv=0.0 seed=3
t=0-1824 outcome=loss survival=1824/3500 realized_gap=13.50 cv=0.22 dispatches=132 log_steps=114 deposits(bin)=32
t=0-1824 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1824 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-1824 digest_version=1.1 est_tokens=2722 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=350 10% T=22 P=5 B=14 (OBS t=508) I=100.0
t=700 20% T=22 P=5 B=14 (OBS t=508) I=100.0
t=1050 30% T=10 P=10 B=9 (OBS t=1002) I=100.0
t=1400 40% T=0 P=6 B=19 (OBS t=1509) I=76.6
t=1750 50% T=0 P=6 B=19 (OBS t=1509) I=11.2
t=443 power first <= 25% (controller critical= readout)
t=573 power first <= 10% (controller critical= readout)
t=1249 power first <= 0% (controller critical= readout)
t=1418 thermal first <= 25% (controller critical= readout)
t=1418 thermal first <= 10% (controller critical= readout)
t=1418 thermal first <= 0% (controller critical= readout)
t=1245 integrity first < 100 (99.85)
t=1824 integrity floor 0.00
t=1824 DEATH killing lane (last critical readout): thermal (0% at t=1743)

## T. TRIP/CYCLE TABLE
t=3-406 A0.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 214t in 5 spans (long: t=171-197,t=202-249,t=254-301,t=306-353,t=358-405)
t=406-809 A0.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 214t in 5 spans (long: t=574-600,t=605-652,t=657-704,t=709-756,t=761-808)
t=809-1225 A0.C3 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 214t in 5 spans (long: t=990-1016,t=1021-1068,t=1073-1120,t=1125-1172,t=1177-1224)
t=1225-1628 A0.C4 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 201t in 5 spans (long: t=1393-1419,t=1437-1471,t=1476-1523,t=1528-1575,t=1580-1627)
t=1628-1827 A0.C5 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t
t=0-1824 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=365t idle=843t (46.2%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}
t=16-419 A1.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 214t in 5 spans (long: t=184-210,t=215-262,t=267-314,t=319-366,t=371-418)
t=419-822 A1.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 214t in 5 spans (long: t=587-613,t=618-665,t=670-717,t=722-769,t=774-821)
t=822-1238 A1.C3 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 214t in 5 spans (long: t=1003-1029,t=1034-1081,t=1086-1133,t=1138-1185,t=1190-1237)
t=1238-1641 A1.C4 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 202t in 5 spans (long: t=1406-1432,t=1449-1484,t=1489-1536,t=1541-1588,t=1593-1640)
t=1641-1827 A1.C5 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t
t=0-1824 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=362t idle=858t (47.0%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}

## E. EVENT LOG
t=1245-1824 E.1 integrity 100.0->0.0 (declining)
t=1249 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 Z3 move
t=1418 E.3 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=1827 E.4 end of metrics log outcome=loss
t=1535-1824 TERMINAL SEGMENT (last 15 logged steps):
t=1535 A1 process critical=thermal(0%) energy=100
t=1548 A0 deposit critical=thermal(0%) energy=100
t=1561 A1 deposit critical=thermal(0%) energy=100
t=1574 A0 process critical=thermal(0%) energy=100
t=1587 A1 process critical=thermal(0%) energy=100
t=1600 A0 deposit critical=thermal(0%) energy=100
t=1613 A1 deposit critical=thermal(0%) energy=100
t=1652 A0 gather critical=thermal(0%) energy=88
t=1665 A1 gather critical=thermal(0%) energy=88
t=1678 A0 gather critical=thermal(0%) energy=88
t=1691 A1 gather critical=thermal(0%) energy=88
t=1704 A0 gather critical=thermal(0%) energy=87
t=1717 A1 gather critical=thermal(0%) energy=87
t=1730 A0 gather critical=thermal(0%) energy=86
t=1743 A1 gather critical=thermal(0%) energy=86

## C. CONTROLLER TURN USE
t=0-350 log_steps=24 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 6, 'deposit': 6} bin_action_starts=18 | per-agent A0:12 A1:12
t=350-700 log_steps=22 {'process': 6, 'deposit': 6, 'gather': 8, 'noop': 2} bin_action_starts=18 | per-agent A0:11 A1:11
t=700-1050 log_steps=21 {'process': 6, 'deposit': 5, 'gather': 8, 'noop': 2} bin_action_starts=18 | per-agent A0:11 A1:10
t=1050-1400 log_steps=22 {'deposit': 7, 'process': 6, 'gather': 8, 'noop': 1} bin_action_starts=18 | per-agent A0:11 A1:11
t=1400-1750 log_steps=25 {'noop': 1, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=18 | per-agent A0:12 A1:13
t=1750-2100 log_steps=0 {} bin_action_starts=2 | per-agent 
t=0-1824 critical-lane priority flips per 1000 ticks: 0:2 1000:2
t=0-1824 gathers in a zone not serving the critical lane at dispatch: 0/40

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(67%) energy=100
t=14 A1 move_to critical=thermal(66%) energy=100
t=27 A0 gather critical=thermal(65%) energy=88
t=40 A1 gather critical=thermal(63%) energy=88
t=53 A0 gather critical=thermal(62%) energy=88
t=66 A1 gather critical=thermal(61%) energy=88
t=79 A0 gather critical=thermal(60%) energy=87
t=92 A1 gather critical=thermal(59%) energy=87
t=105 A0 gather critical=thermal(58%) energy=86
t=118 A1 gather critical=thermal(57%) energy=86
t=170 A0 noop critical=thermal(53%) energy=100
t=183 A1 noop critical=thermal(52%) energy=100
t=196 A0 process critical=thermal(51%) energy=100
t=209 A1 process critical=thermal(50%) energy=100
t=222 A0 deposit critical=thermal(49%) energy=100
t=235 A1 deposit critical=power(53%) energy=100
t=248 A0 process critical=power(51%) energy=100
t=261 A1 process critical=power(49%) energy=100
t=274 A0 deposit critical=power(47%) energy=100
t=287 A1 deposit critical=power(46%) energy=100
t=300 A0 process critical=power(44%) energy=100
t=313 A1 process critical=power(42%) energy=100
t=326 A0 deposit critical=power(41%) energy=100
t=339 A1 deposit critical=power(39%) energy=100
t=352 A0 process critical=power(37%) energy=100
t=365 A1 process critical=power(35%) energy=100
t=378 A0 deposit critical=power(34%) energy=100
t=391 A1 deposit critical=power(32%) energy=100
t=430 A0 gather critical=power(27%) energy=86
t=443 A1 gather critical=power(25%) energy=86
t=456 A0 gather critical=power(24%) energy=86
t=469 A1 gather critical=power(22%) energy=86
t=482 A0 gather critical=power(20%) energy=86
t=495 A1 gather critical=power(18%) energy=86
t=508 A0 gather critical=power(17%) energy=85
t=521 A1 gather critical=power(15%) energy=85
t=573 A0 noop critical=power(8%) energy=97
t=586 A1 noop critical=power(6%) energy=97
t=599 A0 process critical=power(5%) energy=100
t=612 A1 process critical=power(3%) energy=100
t=625 A0 deposit critical=power(1%) energy=100
t=638 A1 deposit critical=power(10%) energy=100
t=651 A0 process critical=power(18%) energy=100
t=664 A1 process critical=power(16%) energy=100
t=677 A0 deposit critical=power(15%) energy=100
t=690 A1 deposit critical=power(23%) energy=100
t=703 A0 process critical=power(31%) energy=100
t=716 A1 process critical=power(29%) energy=100
t=729 A0 deposit critical=power(28%) energy=100
t=742 A1 deposit critical=power(36%) energy=100
t=755 A0 process critical=biofilter(39%) energy=100
t=768 A1 process critical=biofilter(38%) energy=100
t=781 A0 deposit critical=biofilter(38%) energy=100
t=794 A1 deposit critical=biofilter(37%) energy=100
t=833 A0 gather critical=biofilter(36%) energy=81
t=846 A1 gather critical=biofilter(36%) energy=81
t=859 A0 gather critical=biofilter(35%) energy=80
t=872 A1 gather critical=biofilter(35%) energy=80
t=885 A0 gather critical=biofilter(34%) energy=80
t=898 A1 gather critical=biofilter(34%) energy=80
t=911 A0 gather critical=biofilter(33%) energy=79
t=924 A1 gather critical=biofilter(33%) energy=79
t=989 A0 noop critical=biofilter(30%) energy=92
t=1002 A1 noop critical=biofilter(30%) energy=92
t=1015 A0 process critical=biofilter(29%) energy=100
t=1028 A1 process critical=power(28%) energy=100
t=1041 A0 deposit critical=power(27%) energy=100
t=1054 A1 deposit critical=power(25%) energy=100
t=1067 A0 process critical=power(23%) energy=100
t=1080 A1 process critical=power(22%) energy=100
t=1093 A0 deposit critical=power(20%) energy=100
t=1106 A1 deposit critical=power(18%) energy=100
t=1119 A0 process critical=power(17%) energy=100
t=1132 A1 process critical=power(15%) energy=100
t=1145 A0 deposit critical=power(13%) energy=100
t=1158 A1 deposit critical=power(11%) energy=100
t=1171 A0 process critical=power(10%) energy=100
t=1184 A1 process critical=power(8%) energy=100
t=1197 A0 deposit critical=power(6%) energy=100
t=1210 A1 deposit critical=power(5%) energy=100
t=1249 A0 gather critical=power(0%) energy=86
t=1262 A1 gather critical=power(0%) energy=86
t=1275 A0 gather critical=power(0%) energy=86
t=1288 A1 gather critical=power(0%) energy=86
t=1301 A0 gather critical=power(0%) energy=86
t=1314 A1 gather critical=power(0%) energy=86
t=1327 A0 gather critical=power(0%) energy=85
t=1340 A1 gather critical=power(0%) energy=85
t=1392 A0 noop critical=power(0%) energy=97
t=1405 A1 noop critical=power(0%) energy=97
t=1418 A0 process critical=thermal(0%) energy=100
t=1431 A1 process critical=thermal(0%) energy=100
t=1444 A0 deposit critical=thermal(0%) energy=100
t=1457 A1 deposit critical=thermal(0%) energy=100
t=1470 A0 process critical=thermal(0%) energy=100
t=1483 A1 process critical=thermal(0%) energy=100
t=1496 A0 deposit critical=thermal(0%) energy=100
t=1509 A1 deposit critical=thermal(0%) energy=100
t=1522 A0 process critical=thermal(0%) energy=100
t=1535 A1 process critical=thermal(0%) energy=100
t=1548 A0 deposit critical=thermal(0%) energy=100
t=1561 A1 deposit critical=thermal(0%) energy=100
t=1574 A0 process critical=thermal(0%) energy=100
t=1587 A1 process critical=thermal(0%) energy=100
t=1600 A0 deposit critical=thermal(0%) energy=100
t=1613 A1 deposit critical=thermal(0%) energy=100
t=1652 A0 gather critical=thermal(0%) energy=88
t=1665 A1 gather critical=thermal(0%) energy=88
t=1678 A0 gather critical=thermal(0%) energy=88
t=1691 A1 gather critical=thermal(0%) energy=88
t=1704 A0 gather critical=thermal(0%) energy=87
t=1717 A1 gather critical=thermal(0%) energy=87
t=1730 A0 gather critical=thermal(0%) energy=86
t=1743 A1 gather critical=thermal(0%) energy=86
