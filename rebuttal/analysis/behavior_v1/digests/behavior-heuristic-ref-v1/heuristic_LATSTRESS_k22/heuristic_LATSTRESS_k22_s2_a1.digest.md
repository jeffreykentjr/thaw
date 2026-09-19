## H. HEADER
t=0-1643 unit_id=behavior-heuristic-ref-v1/heuristic_LATSTRESS_k22/s2_a1 controller=heuristic condition=heuristic_LATSTRESS_k22 config=latstress_1x arm=k22 K=22 jitter_cv=0.0 seed=2
t=0-1643 outcome=loss survival=1643/3500 realized_gap=22.61 cv=0.23 dispatches=73 log_steps=63 deposits(bin)=16
t=0-1643 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1643 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-1643 digest_version=1.1 est_tokens=1884 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=350 10% T=16 P=5 B=14 (OBS t=507) I=100.0
t=700 20% T=16 P=5 B=14 (OBS t=507) I=90.2
t=1050 30% T=10 P=0 B=9 (OBS t=1013) I=43.3
t=1400 40% T=0 P=4 B=3 (OBS t=1519) I=43.3
t=441 power first <= 25% (controller critical= readout)
t=573 power first <= 10% (controller critical= readout)
t=639 power first <= 0% (controller critical= readout)
t=1145 thermal first <= 25% (controller critical= readout)
t=1299 thermal first <= 10% (controller critical= readout)
t=1431 thermal first <= 0% (controller critical= readout)
t=636 integrity first < 100 (99.85)
t=1643 integrity floor 0.00
t=1643 DEATH killing lane (last critical readout): thermal (0% at t=1629)

## T. TRIP/CYCLE TABLE
t=3-663 A0.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 376t in 5 spans (long: t=266-310,t=315-398,t=403-486,t=491-574,t=579-662)
t=663-1323 A0.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 362t in 5 spans (long: t=926-970,t=989-1058,t=1063-1146,t=1151-1234,t=1239-1322)
t=1323-1645 A0.C3 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t
t=0-1643 A0 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 8, 'P': 4} mean_cycle=547t idle=738t (44.9%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 8, 'deposit': 8}
t=25-685 A1.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 376t in 5 spans (long: t=288-332,t=337-420,t=425-508,t=513-596,t=601-684)
t=685-1345 A1.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 362t in 5 spans (long: t=948-992,t=1011-1080,t=1085-1168,t=1173-1256,t=1261-1344)
t=1345-1645 A1.C3 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t
t=0-1643 A1 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 8, 'P': 4} mean_cycle=540t idle=761t (46.3%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 12, 'noop': 2, 'process': 8, 'deposit': 8}

## E. EVENT LOG
t=636-1013 E.1 integrity 100.0->43.3 (declining)
t=639 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=1417-1643 E.3 integrity 43.3->0.0 (declining)
t=1431 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z2 noop, A1 Z2 noop
t=1645 E.5 end of metrics log outcome=loss
t=1189-1643 TERMINAL SEGMENT (last 15 logged steps):
t=1189 A0 deposit critical=power(17%) energy=100
t=1211 A1 deposit critical=thermal(16%) energy=100
t=1233 A0 process critical=thermal(15%) energy=100
t=1255 A1 process critical=thermal(13%) energy=100
t=1277 A0 deposit critical=thermal(11%) energy=100
t=1299 A1 deposit critical=thermal(9%) energy=100
t=1365 A0 gather critical=thermal(4%) energy=88
t=1387 A1 gather critical=thermal(2%) energy=88
t=1409 A0 gather critical=thermal(1%) energy=88
t=1431 A1 gather critical=thermal(0%) energy=88
t=1453 A0 gather critical=thermal(0%) energy=87
t=1475 A1 gather critical=thermal(0%) energy=87
t=1497 A0 gather critical=thermal(0%) energy=86
t=1519 A1 gather critical=thermal(0%) energy=86
t=1629 A0 noop critical=thermal(0%) energy=91

## C. CONTROLLER TURN USE
t=0-350 log_steps=14 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 2} bin_action_starts=14 | per-agent A0:7 A1:7
t=350-700 log_steps=14 {'deposit': 8, 'process': 6} bin_action_starts=8 | per-agent A0:7 A1:7
t=700-1050 log_steps=14 {'gather': 8, 'noop': 2, 'process': 2, 'deposit': 2} bin_action_starts=12 | per-agent A0:7 A1:7
t=1050-1400 log_steps=14 {'process': 6, 'deposit': 6, 'gather': 2} bin_action_starts=10 | per-agent A0:7 A1:7
t=1400-1750 log_steps=7 {'gather': 6, 'noop': 1} bin_action_starts=8 | per-agent A0:4 A1:3
t=0-1643 critical-lane priority flips per 1000 ticks: 0:1 1000:3
t=0-1643 gathers in a zone not serving the critical lane at dispatch: 0/24

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(67%) energy=100
t=23 A1 move_to critical=thermal(65%) energy=100
t=45 A0 gather critical=thermal(63%) energy=88
t=67 A1 gather critical=thermal(61%) energy=88
t=89 A0 gather critical=thermal(60%) energy=88
t=111 A1 gather critical=thermal(58%) energy=88
t=133 A0 gather critical=thermal(56%) energy=87
t=155 A1 gather critical=thermal(54%) energy=87
t=177 A0 gather critical=thermal(53%) energy=86
t=199 A1 gather critical=thermal(51%) energy=86
t=265 A0 noop critical=thermal(45%) energy=100
t=287 A1 noop critical=thermal(44%) energy=100
t=309 A0 process critical=thermal(42%) energy=100
t=331 A1 process critical=power(40%) energy=100
t=353 A0 deposit critical=power(37%) energy=100
t=375 A1 deposit critical=power(34%) energy=100
t=397 A0 process critical=power(31%) energy=100
t=419 A1 process critical=power(28%) energy=100
t=441 A0 deposit critical=power(25%) energy=100
t=463 A1 deposit critical=power(23%) energy=100
t=485 A0 process critical=power(20%) energy=100
t=507 A1 process critical=power(17%) energy=100
t=529 A0 deposit critical=power(14%) energy=100
t=551 A1 deposit critical=power(11%) energy=100
t=573 A0 process critical=power(8%) energy=100
t=595 A1 process critical=power(5%) energy=100
t=617 A0 deposit critical=power(2%) energy=100
t=639 A1 deposit critical=power(0%) energy=100
t=705 A0 gather critical=power(0%) energy=86
t=727 A1 gather critical=power(0%) energy=86
t=749 A0 gather critical=power(0%) energy=86
t=771 A1 gather critical=power(0%) energy=86
t=793 A0 gather critical=power(0%) energy=86
t=815 A1 gather critical=power(0%) energy=86
t=837 A0 gather critical=power(0%) energy=85
t=859 A1 gather critical=power(0%) energy=85
t=925 A0 noop critical=power(0%) energy=100
t=947 A1 noop critical=power(0%) energy=100
t=969 A0 process critical=power(0%) energy=100
t=991 A1 process critical=power(0%) energy=100
t=1013 A0 deposit critical=power(0%) energy=100
t=1035 A1 deposit critical=power(7%) energy=100
t=1057 A0 process critical=power(14%) energy=100
t=1079 A1 process critical=power(11%) energy=100
t=1101 A0 deposit critical=power(8%) energy=100
t=1123 A1 deposit critical=power(16%) energy=100
t=1145 A0 process critical=thermal(22%) energy=100
t=1167 A1 process critical=power(20%) energy=100
t=1189 A0 deposit critical=power(17%) energy=100
t=1211 A1 deposit critical=thermal(16%) energy=100
t=1233 A0 process critical=thermal(15%) energy=100
t=1255 A1 process critical=thermal(13%) energy=100
t=1277 A0 deposit critical=thermal(11%) energy=100
t=1299 A1 deposit critical=thermal(9%) energy=100
t=1365 A0 gather critical=thermal(4%) energy=88
t=1387 A1 gather critical=thermal(2%) energy=88
t=1409 A0 gather critical=thermal(1%) energy=88
t=1431 A1 gather critical=thermal(0%) energy=88
t=1453 A0 gather critical=thermal(0%) energy=87
t=1475 A1 gather critical=thermal(0%) energy=87
t=1497 A0 gather critical=thermal(0%) energy=86
t=1519 A1 gather critical=thermal(0%) energy=86
t=1629 A0 noop critical=thermal(0%) energy=91
