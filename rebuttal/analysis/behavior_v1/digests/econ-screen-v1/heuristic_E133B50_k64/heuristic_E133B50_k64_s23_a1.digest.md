## H. HEADER
t=0-6844 unit_id=econ-screen-v1/heuristic_E133B50_k64/s23_a1 controller=heuristic condition=heuristic_E133B50_k64 config=econ_m133_b50_1x arm=k64 K=64 jitter_cv=0.5 seed=23
t=0-6844 outcome=loss survival=6844/18000 realized_gap=65.64 cv=0.79 dispatches=102 log_steps=88 deposits(bin)=24
t=0-6844 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-6844 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6844 digest_version=1.1 est_tokens=2191 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=8 B=15 (OBS t=2036) I=100.0
t=3600 20% T=16 P=14 B=12 (OBS t=3506) I=100.0
t=5400 30% T=6 P=3 B=17 (OBS t=5585) I=100.0
t=1513 power first <= 25% (controller critical= readout)
t=2566 power first <= 10% (controller critical= readout)
t=3373 biofilter first <= 25% (controller critical= readout)
t=6098 power first <= 0% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=6844 integrity floor 0.00
t=6844 DEATH killing lane (last critical readout): power (0% at t=6495)

## T. TRIP/CYCLE TABLE
t=21-1690 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 825t in 5 spans
t=1690-3571 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 865t in 5 spans (long: t=2854-3133)
t=3571-5888 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 1001t in 5 spans (long: t=4889-5173,t=5364-5630)
t=5888-6845 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-6844 A0 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'T': 4, 'P': 8, 'B/T': 4} mean_cycle=1706t idle=2691t (39.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 16, 'noop': 3, 'process': 12, 'deposit': 12}
t=154-1814 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 619t in 5 spans
t=1814-3572 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 707t in 5 spans (long: t=2805-3062)
t=3572-5939 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 1009t in 5 spans
t=5939-6845 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-6844 A1 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'T': 4, 'P': 8, 'B/T': 4} mean_cycle=1673t idle=2469t (36.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 16, 'noop': 3, 'process': 12, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5976-6844 E.2 integrity 100.0->0.0 (declining)
t=6098 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 Z3 move
t=6845 E.4 end of metrics log outcome=loss
t=5396-6844 TERMINAL SEGMENT (last 15 logged steps):
t=5396 A1 process critical=power(10%) energy=100
t=5493 A0 deposit critical=power(8%) energy=100
t=5585 A1 deposit critical=power(6%) energy=100
t=5629 A0 process critical=power(6%) energy=100
t=5656 A1 process critical=power(5%) energy=100
t=5776 A0 deposit critical=power(3%) energy=100
t=5867 A1 deposit critical=power(2%) energy=100
t=6098 A0 gather critical=power(0%) energy=100
t=6153 A1 gather critical=power(0%) energy=100
t=6249 A0 gather critical=power(0%) energy=100
t=6319 A1 gather critical=power(0%) energy=100
t=6343 A0 gather critical=power(0%) energy=99
t=6350 A1 gather critical=power(0%) energy=99
t=6396 A0 gather critical=power(0%) energy=99
t=6495 A1 gather critical=power(0%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=28 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=22 | per-agent A0:14 A1:14
t=1800-3600 log_steps=26 {'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:13 A1:13
t=3600-5400 log_steps=20 {'gather': 8, 'noop': 2, 'process': 6, 'deposit': 4} bin_action_starts=16 | per-agent A0:10 A1:10
t=5400-7200 log_steps=14 {'deposit': 4, 'process': 2, 'gather': 8} bin_action_starts=14 | per-agent A0:7 A1:7
t=0-6844 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 4000:1
t=0-6844 gathers in a zone not serving the critical lane at dispatch: 0/32

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=134 A1 move_to critical=thermal(39%) energy=100
t=163 A0 gather critical=thermal(38%) energy=100
t=237 A0 gather critical=thermal(38%) energy=99
t=293 A0 gather critical=thermal(37%) energy=98
t=329 A1 gather critical=thermal(37%) energy=100
t=375 A0 gather critical=thermal(36%) energy=97
t=422 A1 gather critical=thermal(36%) energy=99
t=559 A1 gather critical=thermal(34%) energy=98
t=655 A1 gather critical=thermal(33%) energy=97
t=725 A0 noop critical=thermal(33%) energy=97
t=901 A0 process critical=thermal(31%) energy=100
t=967 A0 deposit critical=thermal(30%) energy=100
t=1023 A0 process critical=power(33%) energy=100
t=1055 A1 noop critical=power(33%) energy=96
t=1067 A0 deposit critical=power(33%) energy=100
t=1127 A1 process critical=power(32%) energy=100
t=1184 A0 process critical=power(31%) energy=100
t=1257 A1 deposit critical=power(29%) energy=100
t=1330 A0 deposit critical=power(28%) energy=100
t=1352 A1 process critical=power(28%) energy=100
t=1392 A0 process critical=power(27%) energy=100
t=1419 A1 deposit critical=power(27%) energy=100
t=1513 A1 process critical=power(25%) energy=100
t=1571 A0 deposit critical=power(24%) energy=100
t=1637 A1 deposit critical=power(23%) energy=100
t=1692 A1 process critical=power(22%) energy=100
t=1735 A1 deposit critical=power(22%) energy=100
t=1870 A0 gather critical=power(19%) energy=100
t=1956 A0 gather critical=power(18%) energy=100
t=1991 A1 gather critical=power(17%) energy=100
t=2036 A0 gather critical=power(17%) energy=99
t=2087 A1 gather critical=power(16%) energy=100
t=2135 A0 gather critical=power(15%) energy=99
t=2211 A1 gather critical=power(14%) energy=99
t=2372 A1 gather critical=power(11%) energy=99
t=2566 A0 noop critical=power(8%) energy=96
t=2655 A0 process critical=power(6%) energy=100
t=2725 A1 noop critical=power(5%) energy=100
t=2736 A0 deposit critical=power(5%) energy=100
t=2774 A1 process critical=power(11%) energy=100
t=2823 A0 process critical=power(10%) energy=100
t=2914 A1 deposit critical=power(8%) energy=100
t=2971 A0 deposit critical=power(13%) energy=100
t=3061 A1 process critical=power(18%) energy=100
t=3132 A0 process critical=power(17%) energy=100
t=3156 A1 deposit critical=power(16%) energy=100
t=3219 A1 process critical=power(21%) energy=100
t=3298 A0 deposit critical=power(20%) energy=100
t=3373 A1 deposit critical=biofilter(24%) energy=100
t=3388 A0 process critical=biofilter(24%) energy=100
t=3463 A1 process critical=biofilter(24%) energy=100
t=3506 A0 deposit critical=biofilter(24%) energy=100
t=3507 A1 deposit critical=biofilter(24%) energy=100
t=3915 A0 gather critical=biofilter(22%) energy=100
t=3990 A1 gather critical=biofilter(22%) energy=100
t=4112 A0 gather critical=biofilter(21%) energy=99
t=4185 A1 gather critical=biofilter(21%) energy=99
t=4216 A0 gather critical=biofilter(21%) energy=99
t=4217 A1 gather critical=biofilter(21%) energy=99
t=4307 A0 gather critical=biofilter(20%) energy=98
t=4308 A1 gather critical=biofilter(20%) energy=98
t=4747 A0 noop critical=biofilter(18%) energy=97
t=4790 A1 noop critical=biofilter(18%) energy=94
t=4858 A0 process critical=biofilter(18%) energy=100
t=4994 A1 process critical=power(16%) energy=100
t=5026 A0 deposit critical=power(16%) energy=100
t=5093 A1 deposit critical=power(14%) energy=100
t=5172 A0 process critical=power(13%) energy=100
t=5217 A1 process critical=power(12%) energy=100
t=5277 A0 deposit critical=power(11%) energy=100
t=5285 A1 deposit critical=power(11%) energy=100
t=5333 A0 process critical=power(11%) energy=100
t=5396 A1 process critical=power(10%) energy=100
t=5493 A0 deposit critical=power(8%) energy=100
t=5585 A1 deposit critical=power(6%) energy=100
t=5629 A0 process critical=power(6%) energy=100
t=5656 A1 process critical=power(5%) energy=100
t=5776 A0 deposit critical=power(3%) energy=100
t=5867 A1 deposit critical=power(2%) energy=100
t=6098 A0 gather critical=power(0%) energy=100
t=6153 A1 gather critical=power(0%) energy=100
t=6249 A0 gather critical=power(0%) energy=100
t=6319 A1 gather critical=power(0%) energy=100
t=6343 A0 gather critical=power(0%) energy=99
t=6350 A1 gather critical=power(0%) energy=99
t=6396 A0 gather critical=power(0%) energy=99
t=6495 A1 gather critical=power(0%) energy=99
