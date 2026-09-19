## H. HEADER
t=0-1612 unit_id=behavior-heuristic-ref-v1/heuristic_LATSTRESS_k24/s2_a1 controller=heuristic condition=heuristic_LATSTRESS_k24 config=latstress_1x arm=k24 K=24 jitter_cv=0.0 seed=2
t=0-1612 outcome=loss survival=1612/3500 realized_gap=24.00 cv=0.00 dispatches=68 log_steps=60 deposits(bin)=16
t=0-1612 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1612 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-1612 digest_version=1.1 est_tokens=1840 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=350 10% T=14 P=5 B=14 (OBS t=505) I=100.0
t=700 20% T=14 P=5 B=14 (OBS t=505) I=90.2
t=1050 30% T=10 P=0 B=9 (OBS t=1009) I=37.7
t=1400 40% T=0 P=8 B=3 (OBS t=1513) I=29.5
t=457 power first <= 25% (controller critical= readout)
t=577 power first <= 10% (controller critical= readout)
t=649 power first <= 0% (controller critical= readout)
t=1249 thermal first <= 25% (controller critical= readout)
t=1297 thermal first <= 10% (controller critical= readout)
t=1417 thermal first <= 0% (controller critical= readout)
t=636 integrity first < 100 (99.85)
t=1612 integrity floor 0.00
t=1612 DEATH killing lane (last critical readout): thermal (0% at t=1609)

## T. TRIP/CYCLE TABLE
t=3-723 A0.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 412t in 5 spans (long: t=290-338,t=343-434,t=439-530,t=535-626,t=631-722)
t=723-1443 A0.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 398t in 5 spans (long: t=1010-1058,t=1077-1154,t=1159-1250,t=1255-1346,t=1351-1442)
t=1443-1614 A0.C3 Z0>Z2 6t | gather x3 Z2(T)x3
t=0-1612 A0 SUMMARY cycles=3 gathers/trip={3: 1, 4: 2} zone_lanes={'T': 7, 'P': 4} mean_cycle=537t idle=810t (50.2%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 11, 'noop': 2, 'process': 8, 'deposit': 8}
t=27-747 A1.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 398t in 5 spans (long: t=314-362,t=367-458,t=463-554,t=559-650,t=669-746)
t=747-1467 A1.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 398t in 5 spans (long: t=1034-1082,t=1101-1178,t=1183-1274,t=1279-1370,t=1375-1466)
t=1467-1614 A1.C3 Z0>Z2 6t | gather x3 Z2(T)x3
t=0-1612 A1 SUMMARY cycles=3 gathers/trip={3: 1, 4: 2} zone_lanes={'T': 7, 'P': 4} mean_cycle=529t idle=821t (50.9%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 11, 'noop': 2, 'process': 8, 'deposit': 8}

## E. EVENT LOG
t=636-1105 E.1 integrity 100.0->29.5 (declining)
t=649 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=1417-1612 E.3 integrity 29.5->0.0 (declining)
t=1417 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=1614 E.5 end of metrics log outcome=loss
t=1225-1612 TERMINAL SEGMENT (last 15 logged steps):
t=1225 A1 deposit critical=power(14%) energy=100
t=1249 A0 process critical=thermal(13%) energy=100
t=1273 A1 process critical=thermal(11%) energy=100
t=1297 A0 deposit critical=thermal(10%) energy=100
t=1321 A1 deposit critical=thermal(8%) energy=100
t=1345 A0 process critical=thermal(6%) energy=100
t=1369 A1 process critical=thermal(4%) energy=100
t=1393 A0 deposit critical=thermal(2%) energy=100
t=1417 A1 deposit critical=thermal(0%) energy=100
t=1489 A0 gather critical=thermal(0%) energy=88
t=1513 A1 gather critical=thermal(0%) energy=88
t=1537 A0 gather critical=thermal(0%) energy=88
t=1561 A1 gather critical=thermal(0%) energy=88
t=1585 A0 gather critical=thermal(0%) energy=87
t=1609 A1 gather critical=thermal(0%) energy=87

## C. CONTROLLER TURN USE
t=0-350 log_steps=13 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 1} bin_action_starts=13 | per-agent A0:7 A1:6
t=350-700 log_steps=15 {'process': 7, 'deposit': 8} bin_action_starts=7 | per-agent A0:7 A1:8
t=700-1050 log_steps=10 {'gather': 8, 'noop': 2} bin_action_starts=12 | per-agent A0:5 A1:5
t=1050-1400 log_steps=15 {'process': 8, 'deposit': 7} bin_action_starts=8 | per-agent A0:8 A1:7
t=1400-1750 log_steps=7 {'deposit': 1, 'gather': 6} bin_action_starts=8 | per-agent A0:3 A1:4
t=0-1612 critical-lane priority flips per 1000 ticks: 0:1 1000:1
t=0-1612 gathers in a zone not serving the critical lane at dispatch: 0/22

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(67%) energy=100
t=25 A1 move_to critical=thermal(65%) energy=100
t=49 A0 gather critical=thermal(63%) energy=88
t=73 A1 gather critical=thermal(61%) energy=88
t=97 A0 gather critical=thermal(59%) energy=88
t=121 A1 gather critical=thermal(57%) energy=88
t=145 A0 gather critical=thermal(55%) energy=87
t=169 A1 gather critical=thermal(53%) energy=87
t=193 A0 gather critical=thermal(51%) energy=86
t=217 A1 gather critical=thermal(49%) energy=86
t=289 A0 noop critical=thermal(44%) energy=100
t=313 A1 noop critical=thermal(42%) energy=100
t=337 A0 process critical=power(39%) energy=100
t=361 A1 process critical=power(36%) energy=100
t=385 A0 deposit critical=power(33%) energy=100
t=409 A1 deposit critical=power(30%) energy=100
t=433 A0 process critical=power(27%) energy=100
t=457 A1 process critical=power(23%) energy=100
t=481 A0 deposit critical=power(20%) energy=100
t=505 A1 deposit critical=power(17%) energy=100
t=529 A0 process critical=power(14%) energy=100
t=553 A1 process critical=power(11%) energy=100
t=577 A0 deposit critical=power(8%) energy=100
t=601 A1 deposit critical=power(4%) energy=100
t=625 A0 process critical=power(1%) energy=100
t=649 A1 process critical=power(0%) energy=100
t=673 A0 deposit critical=power(0%) energy=100
t=697 A1 deposit critical=power(0%) energy=100
t=769 A0 gather critical=power(0%) energy=86
t=793 A1 gather critical=power(0%) energy=86
t=817 A0 gather critical=power(0%) energy=86
t=841 A1 gather critical=power(0%) energy=86
t=865 A0 gather critical=power(0%) energy=86
t=889 A1 gather critical=power(0%) energy=86
t=913 A0 gather critical=power(0%) energy=85
t=937 A1 gather critical=power(0%) energy=85
t=1009 A0 noop critical=power(0%) energy=100
t=1033 A1 noop critical=power(0%) energy=100
t=1057 A0 process critical=power(0%) energy=100
t=1081 A1 process critical=power(0%) energy=100
t=1105 A0 deposit critical=power(0%) energy=100
t=1129 A1 deposit critical=power(7%) energy=100
t=1153 A0 process critical=power(14%) energy=100
t=1177 A1 process critical=power(11%) energy=100
t=1201 A0 deposit critical=power(7%) energy=100
t=1225 A1 deposit critical=power(14%) energy=100
t=1249 A0 process critical=thermal(13%) energy=100
t=1273 A1 process critical=thermal(11%) energy=100
t=1297 A0 deposit critical=thermal(10%) energy=100
t=1321 A1 deposit critical=thermal(8%) energy=100
t=1345 A0 process critical=thermal(6%) energy=100
t=1369 A1 process critical=thermal(4%) energy=100
t=1393 A0 deposit critical=thermal(2%) energy=100
t=1417 A1 deposit critical=thermal(0%) energy=100
t=1489 A0 gather critical=thermal(0%) energy=88
t=1513 A1 gather critical=thermal(0%) energy=88
t=1537 A0 gather critical=thermal(0%) energy=88
t=1561 A1 gather critical=thermal(0%) energy=88
t=1585 A0 gather critical=thermal(0%) energy=87
t=1609 A1 gather critical=thermal(0%) energy=87
