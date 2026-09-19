## H. HEADER
t=0-4127 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k96/s1_a1 controller=heuristic condition=heuristic_L1_k96 config=level1_1x arm=k96 K=96 jitter_cv=0.5 seed=1
t=0-4127 outcome=loss survival=4127/18000 realized_gap=104.10 cv=0.38 dispatches=40 log_steps=36 deposits(bin)=8
t=0-4127 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-4127 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-4127 digest_version=1.1 est_tokens=1340 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=14 P=13 B=17 (OBS t=1527) I=100.0
t=3600 20% T=21 P=0 B=14 (OBS t=3540) I=52.6
t=1 thermal first <= 25% (controller critical= readout)
t=1270 power first <= 25% (controller critical= readout)
t=1844 power first <= 10% (controller critical= readout)
t=3392 power first <= 0% (controller critical= readout)
t=3127 integrity first < 100 (99.90)
t=4127 integrity floor 0.00
t=4127 DEATH killing lane (last critical readout): power (0% at t=4061)

## T. TRIP/CYCLE TABLE
t=21-3175 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1858t in 5 spans (long: t=1301-1845,t=1875-2335,t=2365-2793,t=2823-3156)
t=3175-4127 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-4127 A0 SUMMARY cycles=2 gathers/trip={4: 2} zone_lanes={'T': 4, 'P': 4} mean_cycle=2053t idle=1858t (45.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 8, 'noop': 1, 'process': 4, 'deposit': 4}
t=179-3306 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1872t in 5 spans (long: t=1447-1934,t=1964-2413,t=2443-2895,t=2925-3287)
t=3306-4127 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-4127 A1 SUMMARY cycles=2 gathers/trip={4: 2} zone_lanes={'T': 4, 'P': 4} mean_cycle=1974t idle=2031t (49.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 8, 'noop': 1, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=3127-4127 E.1 integrity 100.0->0.0 (declining, until end)
t=3392 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 route>Z3 move
t=4127 E.3 end of metrics log outcome=loss
t=2412-4127 TERMINAL SEGMENT (last 15 logged steps):
t=2412 A1 process critical=power(6%) energy=100
t=2518 A0 deposit critical=power(5%) energy=100
t=2663 A1 deposit critical=power(4%) energy=100
t=2792 A0 process critical=power(3%) energy=100
t=2894 A1 process critical=power(2%) energy=100
t=2938 A0 deposit critical=power(2%) energy=100
t=3055 A1 deposit critical=power(1%) energy=100
t=3392 A0 gather critical=power(0%) energy=100
t=3540 A1 gather critical=power(0%) energy=100
t=3634 A0 gather critical=power(0%) energy=100
t=3740 A1 gather critical=power(0%) energy=100
t=3868 A0 gather critical=power(0%) energy=99
t=3912 A1 gather critical=power(0%) energy=99
t=3989 A0 gather critical=power(0%) energy=99
t=4061 A1 gather critical=power(0%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=16 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 2, 'deposit': 2} bin_action_starts=14 | per-agent A0:8 A1:8
t=1800-3600 log_steps=14 {'process': 6, 'deposit': 6, 'gather': 2} bin_action_starts=10 | per-agent A0:7 A1:7
t=3600-5400 log_steps=6 {'gather': 6} bin_action_starts=6 | per-agent A0:3 A1:3
t=0-4127 critical-lane priority flips per 1000 ticks: 1000:1
t=0-4127 gathers in a zone not serving the critical lane at dispatch: 0/16

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=159 A1 move_to critical=thermal(19%) energy=100
t=325 A0 gather critical=thermal(19%) energy=100
t=424 A1 gather critical=thermal(18%) energy=100
t=483 A0 gather critical=thermal(18%) energy=99
t=527 A1 gather critical=thermal(18%) energy=99
t=625 A0 gather critical=thermal(18%) energy=98
t=672 A1 gather critical=thermal(17%) energy=98
t=699 A0 gather critical=thermal(17%) energy=97
t=805 A1 gather critical=thermal(17%) energy=97
t=1177 A0 noop critical=thermal(16%) energy=100
t=1270 A0 process critical=power(15%) energy=100
t=1294 A1 noop critical=power(15%) energy=100
t=1416 A1 process critical=power(14%) energy=100
t=1527 A0 deposit critical=power(13%) energy=100
t=1738 A1 deposit critical=power(11%) energy=100
t=1844 A0 process critical=power(10%) energy=100
t=1933 A1 process critical=power(10%) energy=100
t=2088 A0 deposit critical=power(8%) energy=100
t=2194 A1 deposit critical=power(7%) energy=100
t=2334 A0 process critical=power(6%) energy=100
t=2412 A1 process critical=power(6%) energy=100
t=2518 A0 deposit critical=power(5%) energy=100
t=2663 A1 deposit critical=power(4%) energy=100
t=2792 A0 process critical=power(3%) energy=100
t=2894 A1 process critical=power(2%) energy=100
t=2938 A0 deposit critical=power(2%) energy=100
t=3055 A1 deposit critical=power(1%) energy=100
t=3392 A0 gather critical=power(0%) energy=100
t=3540 A1 gather critical=power(0%) energy=100
t=3634 A0 gather critical=power(0%) energy=100
t=3740 A1 gather critical=power(0%) energy=100
t=3868 A0 gather critical=power(0%) energy=99
t=3912 A1 gather critical=power(0%) energy=99
t=3989 A0 gather critical=power(0%) energy=99
t=4061 A1 gather critical=power(0%) energy=99
