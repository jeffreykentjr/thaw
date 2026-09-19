## H. HEADER
t=0-6844 unit_id=behavior-heuristic-ref-v1/heuristic_cw_E133B50_k64/s1_a1 controller=heuristic_cw condition=heuristic_cw_E133B50_k64 config=econ_m133_b50_1x arm=k64 K=64 jitter_cv=0.0 seed=1
t=0-6844 outcome=loss survival=6844/18000 realized_gap=74.55 cv=0.61 dispatches=92 log_steps=80 deposits(bin)=24
t=0-6844 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-6844 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6844 digest_version=1.1 est_tokens=2098 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=22 P=8 B=15 (OBS t=2049) I=100.0
t=3600 20% T=16 P=2 B=12 (OBS t=3521) I=59.1
t=5400 30% T=6 P=7 B=7 (OBS t=5505) I=59.1
t=1537 power first <= 25% (controller critical= readout)
t=2433 power first <= 10% (controller critical= readout)
t=3201 power first <= 0% (controller critical= readout)
t=4161 biofilter first <= 25% (controller critical= readout)
t=5569 thermal first <= 25% (controller critical= readout)
t=3049 integrity first < 100 (99.90)
t=6844 integrity floor 0.00
t=6844 DEATH killing lane (last critical readout): power (0% at t=6721)

## T. TRIP/CYCLE TABLE
t=21-2197 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1032t in 5 spans
t=2197-4309 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 879t in 5 spans
t=4309-6677 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 879t in 5 spans
t=6677-6847 A0.C4 Z0>Z3 150t | ABORTED no gather
t=0-6844 A0 SUMMARY cycles=4 gathers/trip={0: 1, 4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=1706t idle=2790t (40.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 12, 'deposit': 12}
t=85-2261 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1032t in 5 spans
t=2261-4437 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 970t in 5 spans
t=4437-6805 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 879t in 5 spans
t=6805-6847 A1.C4 Z0>? ?t | ABORTED no gather
t=0-6844 A1 SUMMARY cycles=4 gathers/trip={0: 1, 4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=1690t idle=2946t (43.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 12, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=3049-3457 E.2 integrity 100.0->59.1 (declining)
t=3201 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=6384-6844 E.4 integrity 59.1->0.0 (declining)
t=6847 E.5 end of metrics log outcome=loss
t=5761-6844 TERMINAL SEGMENT (last 15 logged steps):
t=5761 A0 deposit critical=power(10%) energy=100
t=5825 A1 process critical=power(9%) energy=100
t=5889 A0 process critical=power(8%) energy=100
t=5953 A1 deposit critical=power(7%) energy=100
t=6017 A0 deposit critical=power(6%) energy=100
t=6081 A1 process critical=power(5%) energy=100
t=6145 A0 process critical=power(4%) energy=100
t=6209 A1 deposit critical=power(3%) energy=100
t=6273 A0 deposit critical=power(2%) energy=100
t=6337 A1 process critical=power(1%) energy=100
t=6401 A0 process critical=power(0%) energy=100
t=6465 A1 deposit critical=power(0%) energy=100
t=6529 A1 process critical=power(0%) energy=100
t=6593 A0 deposit critical=power(0%) energy=100
t=6721 A1 deposit critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=23 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 6, 'deposit': 5} bin_action_starts=18 | per-agent A0:12 A1:11
t=1800-3600 log_steps=20 {'deposit': 5, 'process': 5, 'gather': 8, 'noop': 2} bin_action_starts=17 | per-agent A0:10 A1:10
t=3600-5400 log_steps=19 {'deposit': 6, 'process': 5, 'gather': 8} bin_action_starts=17 | per-agent A0:9 A1:10
t=5400-7200 log_steps=18 {'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=10 | per-agent A0:9 A1:9
t=0-6844 critical-lane priority flips per 1000 ticks: 1000:1 4000:1 5000:2
t=0-6844 gathers in a zone not serving the critical lane at dispatch: 0/24

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=65 A1 move_to critical=thermal(39%) energy=100
t=193 A0 gather critical=thermal(38%) energy=88
t=257 A1 gather critical=thermal(37%) energy=88
t=321 A0 gather critical=thermal(37%) energy=88
t=385 A1 gather critical=thermal(36%) energy=88
t=449 A0 gather critical=thermal(36%) energy=87
t=513 A1 gather critical=thermal(35%) energy=87
t=577 A0 gather critical=thermal(34%) energy=86
t=641 A1 gather critical=thermal(34%) energy=86
t=1025 A0 noop critical=thermal(30%) energy=97
t=1089 A1 noop critical=thermal(29%) energy=97
t=1153 A0 process critical=thermal(28%) energy=100
t=1217 A1 process critical=thermal(28%) energy=100
t=1281 A0 deposit critical=thermal(27%) energy=100
t=1345 A1 deposit critical=power(28%) energy=100
t=1409 A0 process critical=power(27%) energy=100
t=1473 A1 process critical=power(26%) energy=100
t=1537 A0 deposit critical=power(25%) energy=100
t=1601 A1 deposit critical=power(24%) energy=100
t=1665 A0 process critical=power(23%) energy=100
t=1729 A1 process critical=power(22%) energy=100
t=1793 A0 deposit critical=power(21%) energy=100
t=1857 A1 deposit critical=power(20%) energy=100
t=1921 A0 process critical=power(18%) energy=100
t=1985 A1 process critical=power(17%) energy=100
t=2049 A0 deposit critical=power(16%) energy=100
t=2113 A1 deposit critical=power(15%) energy=100
t=2369 A0 gather critical=power(11%) energy=86
t=2433 A1 gather critical=power(10%) energy=86
t=2497 A0 gather critical=power(9%) energy=86
t=2561 A1 gather critical=power(8%) energy=86
t=2625 A0 gather critical=power(7%) energy=86
t=2689 A1 gather critical=power(6%) energy=86
t=2753 A0 gather critical=power(5%) energy=85
t=2817 A1 gather critical=power(4%) energy=85
t=3201 A0 noop critical=power(0%) energy=90
t=3265 A1 noop critical=power(0%) energy=90
t=3329 A0 process critical=power(0%) energy=100
t=3393 A1 process critical=power(0%) energy=100
t=3457 A0 deposit critical=power(0%) energy=100
t=3521 A0 process critical=power(5%) energy=100
t=3585 A1 deposit critical=power(4%) energy=100
t=3649 A0 deposit critical=power(9%) energy=100
t=3713 A1 process critical=power(14%) energy=100
t=3777 A0 process critical=power(13%) energy=100
t=3841 A1 deposit critical=power(12%) energy=100
t=3905 A0 deposit critical=power(17%) energy=100
t=3969 A1 process critical=power(22%) energy=100
t=4033 A0 process critical=power(21%) energy=100
t=4097 A1 deposit critical=power(20%) energy=100
t=4161 A0 deposit critical=biofilter(21%) energy=100
t=4225 A1 process critical=biofilter(21%) energy=100
t=4353 A1 deposit critical=biofilter(20%) energy=100
t=4609 A0 gather critical=biofilter(19%) energy=81
t=4673 A0 gather critical=biofilter(19%) energy=80
t=4737 A1 gather critical=biofilter(18%) energy=81
t=4801 A0 gather critical=biofilter(18%) energy=80
t=4865 A1 gather critical=biofilter(18%) energy=80
t=4929 A0 gather critical=biofilter(17%) energy=79
t=4993 A1 gather critical=biofilter(17%) energy=80
t=5121 A1 gather critical=biofilter(16%) energy=79
t=5569 A0 noop critical=thermal(12%) energy=95
t=5633 A0 process critical=thermal(12%) energy=100
t=5697 A1 noop critical=thermal(11%) energy=95
t=5761 A0 deposit critical=power(10%) energy=100
t=5825 A1 process critical=power(9%) energy=100
t=5889 A0 process critical=power(8%) energy=100
t=5953 A1 deposit critical=power(7%) energy=100
t=6017 A0 deposit critical=power(6%) energy=100
t=6081 A1 process critical=power(5%) energy=100
t=6145 A0 process critical=power(4%) energy=100
t=6209 A1 deposit critical=power(3%) energy=100
t=6273 A0 deposit critical=power(2%) energy=100
t=6337 A1 process critical=power(1%) energy=100
t=6401 A0 process critical=power(0%) energy=100
t=6465 A1 deposit critical=power(0%) energy=100
t=6529 A1 process critical=power(0%) energy=100
t=6593 A0 deposit critical=power(0%) energy=100
t=6721 A1 deposit critical=power(0%) energy=100
