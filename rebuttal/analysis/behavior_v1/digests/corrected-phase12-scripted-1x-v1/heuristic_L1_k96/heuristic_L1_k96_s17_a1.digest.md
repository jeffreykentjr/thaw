## H. HEADER
t=0-4127 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k96/s17_a1 controller=heuristic condition=heuristic_L1_k96 config=level1_1x arm=k96 K=96 jitter_cv=0.5 seed=17
t=0-4127 outcome=loss survival=4127/18000 realized_gap=100.67 cv=0.66 dispatches=41 log_steps=36 deposits(bin)=8
t=0-4127 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-4127 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-4127 digest_version=1.1 est_tokens=1338 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=16 P=9 B=17 (OBS t=2009) I=100.0
t=3600 20% T=20 P=0 B=14 (OBS t=3611) I=52.6
t=1 thermal first <= 25% (controller critical= readout)
t=1313 power first <= 25% (controller critical= readout)
t=1817 power first <= 10% (controller critical= readout)
t=3166 power first <= 0% (controller critical= readout)
t=3127 integrity first < 100 (99.90)
t=4127 integrity floor 0.00
t=4127 DEATH killing lane (last critical readout): power (0% at t=4006)

## T. TRIP/CYCLE TABLE
t=21-2912 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1621t in 5 spans (long: t=1344-1818,t=1848-2126,t=2156-2413,t=2443-2893)
t=2912-4127 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-4127 A0 SUMMARY cycles=2 gathers/trip={4: 2} zone_lanes={'T': 4, 'P': 4} mean_cycle=2053t idle=1621t (39.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 8, 'noop': 1, 'process': 4, 'deposit': 4}
t=31-2913 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1458t in 4 spans (long: t=1346-1933,t=1963-2254,t=2512-2894)
t=2913-4127 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-4127 A1 SUMMARY cycles=2 gathers/trip={4: 2} zone_lanes={'T': 4, 'P': 4} mean_cycle=2048t idle=1458t (35.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 8, 'noop': 1, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=3127-4127 E.1 integrity 100.0->0.0 (declining, until end)
t=3166 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 Z3 move
t=4127 E.3 end of metrics log outcome=loss
t=2253-4127 TERMINAL SEGMENT (last 15 logged steps):
t=2253 A1 process critical=power(7%) energy=100
t=2340 A0 deposit critical=power(6%) energy=100
t=2341 A1 deposit critical=power(6%) energy=100
t=2412 A0 process critical=power(6%) energy=100
t=2481 A1 process critical=power(5%) energy=100
t=2545 A0 deposit critical=power(5%) energy=100
t=2740 A1 deposit critical=power(3%) energy=100
t=3166 A0 gather critical=power(0%) energy=100
t=3330 A1 gather critical=power(0%) energy=100
t=3468 A0 gather critical=power(0%) energy=100
t=3469 A1 gather critical=power(0%) energy=100
t=3611 A0 gather critical=power(0%) energy=99
t=3712 A1 gather critical=power(0%) energy=99
t=3884 A0 gather critical=power(0%) energy=99
t=4006 A1 gather critical=power(0%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=16 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 2, 'deposit': 2} bin_action_starts=14 | per-agent A0:8 A1:8
t=1800-3600 log_steps=16 {'process': 6, 'deposit': 6, 'gather': 4} bin_action_starts=12 | per-agent A0:8 A1:8
t=3600-5400 log_steps=4 {'gather': 4} bin_action_starts=5 | per-agent A0:2 A1:2
t=0-4127 critical-lane priority flips per 1000 ticks: 1000:1
t=0-4127 gathers in a zone not serving the critical lane at dispatch: 0/16

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=11 A1 move_to critical=thermal(20%) energy=100
t=229 A0 gather critical=thermal(19%) energy=100
t=315 A1 gather critical=thermal(19%) energy=100
t=419 A0 gather critical=thermal(18%) energy=99
t=440 A1 gather critical=thermal(18%) energy=99
t=524 A0 gather critical=thermal(18%) energy=98
t=600 A1 gather critical=thermal(18%) energy=98
t=743 A0 gather critical=thermal(17%) energy=97
t=847 A1 gather critical=thermal(17%) energy=97
t=1151 A0 noop critical=thermal(16%) energy=92
t=1313 A0 process critical=power(15%) energy=100
t=1314 A1 noop critical=power(14%) energy=100
t=1315 A1 process critical=power(14%) energy=100
t=1511 A0 deposit critical=power(13%) energy=100
t=1688 A1 deposit critical=power(12%) energy=100
t=1817 A0 process critical=power(10%) energy=100
t=1932 A1 process critical=power(10%) energy=100
t=2009 A0 deposit critical=power(9%) energy=100
t=2088 A1 deposit critical=power(8%) energy=100
t=2125 A0 process critical=power(8%) energy=100
t=2253 A1 process critical=power(7%) energy=100
t=2340 A0 deposit critical=power(6%) energy=100
t=2341 A1 deposit critical=power(6%) energy=100
t=2412 A0 process critical=power(6%) energy=100
t=2481 A1 process critical=power(5%) energy=100
t=2545 A0 deposit critical=power(5%) energy=100
t=2740 A1 deposit critical=power(3%) energy=100
t=3166 A0 gather critical=power(0%) energy=100
t=3330 A1 gather critical=power(0%) energy=100
t=3468 A0 gather critical=power(0%) energy=100
t=3469 A1 gather critical=power(0%) energy=100
t=3611 A0 gather critical=power(0%) energy=99
t=3712 A1 gather critical=power(0%) energy=99
t=3884 A0 gather critical=power(0%) energy=99
t=4006 A1 gather critical=power(0%) energy=99
