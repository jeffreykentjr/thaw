## H. HEADER
t=0-1302 unit_id=behavior-heuristic-ref-v1/heuristic_LATSTRESS_k32/s3_a1 controller=heuristic condition=heuristic_LATSTRESS_k32 config=latstress_1x arm=k32 K=32 jitter_cv=0.0 seed=3
t=0-1302 outcome=loss survival=1302/3500 realized_gap=32.00 cv=0.00 dispatches=41 log_steps=36 deposits(bin)=8
t=0-1302 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1302 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-1302 digest_version=1.1 est_tokens=1326 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=350 10% T=8 P=5 B=14 (OBS t=513) I=100.0
t=700 20% T=8 P=5 B=14 (OBS t=513) I=90.2
t=1050 30% T=9 P=0 B=9 (OBS t=1025) I=37.7
t=449 power first <= 25% (controller critical= readout)
t=577 power first <= 10% (controller critical= readout)
t=641 power first <= 0% (controller critical= readout)
t=636 integrity first < 100 (99.85)
t=1302 integrity floor 0.00
t=1302 DEATH killing lane (last critical readout): power (0% at t=1249)

## T. TRIP/CYCLE TABLE
t=3-963 A0.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 528t in 5 spans (long: t=386-450,t=455-578,t=583-706,t=725-834,t=853-962)
t=963-1304 A0.C2 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t
t=0-1302 A0 SUMMARY cycles=2 gathers/trip={4: 2} zone_lanes={'T': 4, 'P': 4} mean_cycle=650t idle=528t (40.6%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 8, 'noop': 1, 'process': 4, 'deposit': 4}
t=35-995 A1.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 528t in 5 spans (long: t=418-482,t=487-610,t=615-738,t=757-866,t=885-994)
t=995-1304 A1.C2 Z0>Z3 8t | gather x4 Z3(P)x4
t=0-1302 A1 SUMMARY cycles=2 gathers/trip={4: 2} zone_lanes={'T': 4, 'P': 4} mean_cycle=634t idle=561t (43.1%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 8, 'noop': 1, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=636-1302 E.1 integrity 100.0->0.0 (declining)
t=641 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=1304 E.3 end of metrics log outcome=loss
t=737-1302 TERMINAL SEGMENT (last 15 logged steps):
t=737 A1 process critical=power(0%) energy=100
t=769 A0 deposit critical=power(0%) energy=100
t=801 A1 deposit critical=power(0%) energy=100
t=833 A0 process critical=power(0%) energy=100
t=865 A1 process critical=power(0%) energy=100
t=897 A0 deposit critical=power(0%) energy=100
t=929 A1 deposit critical=power(0%) energy=100
t=1025 A0 gather critical=power(0%) energy=86
t=1057 A1 gather critical=power(0%) energy=86
t=1089 A0 gather critical=power(0%) energy=86
t=1121 A1 gather critical=power(0%) energy=86
t=1153 A0 gather critical=power(0%) energy=86
t=1185 A1 gather critical=power(0%) energy=86
t=1217 A0 gather critical=power(0%) energy=85
t=1249 A1 gather critical=power(0%) energy=85

## C. CONTROLLER TURN USE
t=0-350 log_steps=10 {'move_to': 2, 'gather': 8} bin_action_starts=11 | per-agent A0:5 A1:5
t=350-700 log_steps=10 {'noop': 2, 'process': 4, 'deposit': 4} bin_action_starts=5 | per-agent A0:5 A1:5
t=700-1050 log_steps=9 {'process': 4, 'deposit': 4, 'gather': 1} bin_action_starts=7 | per-agent A0:5 A1:4
t=1050-1400 log_steps=7 {'gather': 7} bin_action_starts=8 | per-agent A0:3 A1:4
t=0-1302 critical-lane priority flips per 1000 ticks: 0:1
t=0-1302 gathers in a zone not serving the critical lane at dispatch: 0/16

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(67%) energy=100
t=33 A1 move_to critical=thermal(64%) energy=100
t=65 A0 gather critical=thermal(61%) energy=88
t=97 A1 gather critical=thermal(59%) energy=88
t=129 A0 gather critical=thermal(56%) energy=88
t=161 A1 gather critical=thermal(54%) energy=88
t=193 A0 gather critical=thermal(51%) energy=87
t=225 A1 gather critical=thermal(49%) energy=87
t=257 A0 gather critical=thermal(46%) energy=86
t=289 A1 gather critical=thermal(44%) energy=86
t=385 A0 noop critical=power(33%) energy=100
t=417 A1 noop critical=power(29%) energy=100
t=449 A0 process critical=power(24%) energy=100
t=481 A1 process critical=power(20%) energy=100
t=513 A0 deposit critical=power(16%) energy=100
t=545 A1 deposit critical=power(12%) energy=100
t=577 A0 process critical=power(8%) energy=100
t=609 A1 process critical=power(3%) energy=100
t=641 A0 deposit critical=power(0%) energy=100
t=673 A1 deposit critical=power(0%) energy=100
t=705 A0 process critical=power(0%) energy=100
t=737 A1 process critical=power(0%) energy=100
t=769 A0 deposit critical=power(0%) energy=100
t=801 A1 deposit critical=power(0%) energy=100
t=833 A0 process critical=power(0%) energy=100
t=865 A1 process critical=power(0%) energy=100
t=897 A0 deposit critical=power(0%) energy=100
t=929 A1 deposit critical=power(0%) energy=100
t=1025 A0 gather critical=power(0%) energy=86
t=1057 A1 gather critical=power(0%) energy=86
t=1089 A0 gather critical=power(0%) energy=86
t=1121 A1 gather critical=power(0%) energy=86
t=1153 A0 gather critical=power(0%) energy=86
t=1185 A1 gather critical=power(0%) energy=86
t=1217 A0 gather critical=power(0%) energy=85
t=1249 A1 gather critical=power(0%) energy=85
