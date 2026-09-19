## H. HEADER
t=0-5980 unit_id=behavior-heuristic-ref-v1/heuristic_cw_E160S130B50_k64/s3_a1 controller=heuristic_cw condition=heuristic_cw_E160S130B50_k64 config=econ_m160_s130_b50_1x arm=k64 K=64 jitter_cv=0.0 seed=3
t=0-5980 outcome=loss survival=5980/18000 realized_gap=76.31 cv=0.64 dispatches=79 log_steps=69 deposits(bin)=18
t=0-5980 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-5980 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-5980 digest_version=1.1 est_tokens=1964 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=20 P=5 B=14 (OBS t=2049) I=100.0
t=3600 20% T=15 P=2 B=10 (OBS t=3521) I=8.3
t=5400 30% T=3 P=4 B=5 (OBS t=5505) I=8.3
t=1217 thermal first <= 25% (controller critical= readout)
t=1345 power first <= 25% (controller critical= readout)
t=2049 power first <= 10% (controller critical= readout)
t=2561 power first <= 0% (controller critical= readout)
t=3969 biofilter first <= 25% (controller critical= readout)
t=5569 thermal first <= 10% (controller critical= readout)
t=2541 integrity first < 100 (99.90)
t=5980 integrity floor 0.00
t=5980 DEATH killing lane (last critical readout): power (0% at t=5953)

## T. TRIP/CYCLE TABLE
t=21-2197 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1032t in 5 spans
t=2197-4309 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 879t in 5 spans
t=4309-5981 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x2 | deposit x1 | idle 290t in 2 spans
t=0-5980 A0 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=1987t idle=2201t (36.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 10, 'deposit': 9}
t=85-2261 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1032t in 5 spans
t=2261-4437 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 970t in 5 spans
t=4437-5981 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x1 | deposit x1 | idle 128t in 1 spans
t=0-5980 A1 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=1965t idle=2195t (36.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 9, 'deposit': 9}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=2541-3457 E.2 integrity 100.0->8.3 (declining)
t=2561 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=5897-5980 E.4 integrity 8.3->0.0 (declining)
t=5981 E.5 end of metrics log outcome=loss
t=4609-5980 TERMINAL SEGMENT (last 15 logged steps):
t=4609 A0 gather critical=biofilter(15%) energy=81
t=4673 A0 gather critical=biofilter(14%) energy=80
t=4737 A1 gather critical=biofilter(14%) energy=81
t=4801 A0 gather critical=biofilter(13%) energy=80
t=4865 A1 gather critical=biofilter(13%) energy=80
t=4929 A0 gather critical=biofilter(13%) energy=79
t=4993 A1 gather critical=thermal(12%) energy=80
t=5121 A1 gather critical=thermal(11%) energy=79
t=5569 A0 noop critical=thermal(5%) energy=95
t=5633 A0 process critical=thermal(4%) energy=100
t=5697 A1 noop critical=thermal(4%) energy=94
t=5761 A0 deposit critical=power(3%) energy=100
t=5825 A1 process critical=power(1%) energy=100
t=5889 A0 process critical=power(0%) energy=100
t=5953 A1 deposit critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=23 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 6, 'deposit': 5} bin_action_starts=18 | per-agent A0:12 A1:11
t=1800-3600 log_steps=20 {'deposit': 5, 'process': 5, 'gather': 8, 'noop': 2} bin_action_starts=17 | per-agent A0:10 A1:10
t=3600-5400 log_steps=19 {'deposit': 6, 'process': 5, 'gather': 8} bin_action_starts=17 | per-agent A0:9 A1:10
t=5400-7200 log_steps=7 {'noop': 2, 'process': 3, 'deposit': 2} bin_action_starts=3 | per-agent A0:4 A1:3
t=0-5980 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 4000:1 5000:1
t=0-5980 gathers in a zone not serving the critical lane at dispatch: 0/24

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=65 A1 move_to critical=thermal(39%) energy=100
t=193 A0 gather critical=thermal(38%) energy=88
t=257 A1 gather critical=thermal(37%) energy=88
t=321 A0 gather critical=thermal(36%) energy=88
t=385 A1 gather critical=thermal(35%) energy=88
t=449 A0 gather critical=thermal(35%) energy=87
t=513 A1 gather critical=thermal(34%) energy=87
t=577 A0 gather critical=thermal(33%) energy=86
t=641 A1 gather critical=thermal(32%) energy=86
t=1025 A0 noop critical=thermal(28%) energy=97
t=1089 A1 noop critical=thermal(27%) energy=97
t=1153 A0 process critical=thermal(26%) energy=100
t=1217 A1 process critical=thermal(25%) energy=100
t=1281 A0 deposit critical=thermal(25%) energy=100
t=1345 A1 deposit critical=power(24%) energy=100
t=1409 A0 process critical=power(22%) energy=100
t=1473 A1 process critical=power(21%) energy=100
t=1537 A0 deposit critical=power(20%) energy=100
t=1601 A1 deposit critical=power(18%) energy=100
t=1665 A0 process critical=power(17%) energy=100
t=1729 A1 process critical=power(16%) energy=100
t=1793 A0 deposit critical=power(15%) energy=100
t=1857 A1 deposit critical=power(13%) energy=100
t=1921 A0 process critical=power(12%) energy=100
t=1985 A1 process critical=power(11%) energy=100
t=2049 A0 deposit critical=power(10%) energy=100
t=2113 A1 deposit critical=power(8%) energy=100
t=2369 A0 gather critical=power(3%) energy=86
t=2433 A1 gather critical=power(2%) energy=86
t=2497 A0 gather critical=power(1%) energy=86
t=2561 A1 gather critical=power(0%) energy=86
t=2625 A0 gather critical=power(0%) energy=86
t=2689 A1 gather critical=power(0%) energy=86
t=2753 A0 gather critical=power(0%) energy=85
t=2817 A1 gather critical=power(0%) energy=85
t=3201 A0 noop critical=power(0%) energy=90
t=3265 A1 noop critical=power(0%) energy=90
t=3329 A0 process critical=power(0%) energy=100
t=3393 A1 process critical=power(0%) energy=100
t=3457 A0 deposit critical=power(0%) energy=100
t=3521 A0 process critical=power(5%) energy=100
t=3585 A1 deposit critical=power(3%) energy=100
t=3649 A0 deposit critical=power(8%) energy=100
t=3713 A1 process critical=power(13%) energy=100
t=3777 A0 process critical=power(12%) energy=100
t=3841 A1 deposit critical=power(10%) energy=100
t=3905 A0 deposit critical=power(15%) energy=100
t=3969 A1 process critical=biofilter(18%) energy=100
t=4033 A0 process critical=biofilter(18%) energy=100
t=4097 A1 deposit critical=biofilter(17%) energy=100
t=4161 A0 deposit critical=biofilter(17%) energy=100
t=4225 A1 process critical=biofilter(17%) energy=100
t=4353 A1 deposit critical=biofilter(16%) energy=100
t=4609 A0 gather critical=biofilter(15%) energy=81
t=4673 A0 gather critical=biofilter(14%) energy=80
t=4737 A1 gather critical=biofilter(14%) energy=81
t=4801 A0 gather critical=biofilter(13%) energy=80
t=4865 A1 gather critical=biofilter(13%) energy=80
t=4929 A0 gather critical=biofilter(13%) energy=79
t=4993 A1 gather critical=thermal(12%) energy=80
t=5121 A1 gather critical=thermal(11%) energy=79
t=5569 A0 noop critical=thermal(5%) energy=95
t=5633 A0 process critical=thermal(4%) energy=100
t=5697 A1 noop critical=thermal(4%) energy=94
t=5761 A0 deposit critical=power(3%) energy=100
t=5825 A1 process critical=power(1%) energy=100
t=5889 A0 process critical=power(0%) energy=100
t=5953 A1 deposit critical=power(0%) energy=100
