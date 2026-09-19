## H. HEADER
t=0-6844 unit_id=econ-screen-v1/heuristic_E133B50_k64/s1_a1 controller=heuristic condition=heuristic_E133B50_k64 config=econ_m133_b50_1x arm=k64 K=64 jitter_cv=0.5 seed=1
t=0-6844 outcome=loss survival=6844/18000 realized_gap=73.42 cv=0.68 dispatches=94 log_steps=82 deposits(bin)=24
t=0-6844 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-6844 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6844 digest_version=1.1 est_tokens=2218 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=23 P=8 B=15 (OBS t=2032) I=100.0
t=3600 20% T=16 P=4 B=12 (OBS t=3535) I=77.6
t=5400 30% T=6 P=6 B=7 (OBS t=5507) I=77.6
t=1551 power first <= 25% (controller critical= readout)
t=2417 power first <= 10% (controller critical= readout)
t=3057 power first <= 0% (controller critical= readout)
t=3981 biofilter first <= 25% (controller critical= readout)
t=6808 thermal first <= 25% (controller critical= readout)
t=6808 thermal first <= 10% (controller critical= readout)
t=6808 thermal first <= 0% (controller critical= readout)
t=3049 integrity first < 100 (99.90)
t=6844 integrity floor 0.00
t=6844 DEATH killing lane (last critical readout): thermal (0% at t=6829)

## T. TRIP/CYCLE TABLE
t=21-2118 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1117t in 4 spans (long: t=892-1227,t=1257-1552,t=1582-1858)
t=2118-4266 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 981t in 5 spans (long: t=3412-3668,t=3698-3982)
t=4266-6605 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 848t in 5 spans (long: t=5665-5945)
t=6605-6858 A0.C4 Z0>Z3 150t | gather x2 Z3(P)x2
t=0-6844 A0 SUMMARY cycles=4 gathers/trip={2: 1, 4: 3} zone_lanes={'T': 4, 'P': 6, 'B/T': 4} mean_cycle=1709t idle=2946t (43.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 14, 'noop': 3, 'process': 12, 'deposit': 12}
t=126-2276 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1194t in 5 spans (long: t=1187-1459,t=1489-1772)
t=2276-4284 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 923t in 5 spans (long: t=3390-3646)
t=4284-6695 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 871t in 5 spans
t=6695-6858 A1.C4 Z0>Z3 150t | ABORTED no gather
t=0-6844 A1 SUMMARY cycles=4 gathers/trip={0: 1, 4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=1683t idle=3094t (45.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 12, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=3049-3272 E.2 integrity 100.0->77.6 (declining)
t=3057 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 route>Z0 move
t=6199-6844 E.4 integrity 77.6->0.0 (declining)
t=6808 E.5 thermal at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 route>Z3 move
t=6858 E.6 end of metrics log outcome=loss
t=5868-6844 TERMINAL SEGMENT (last 15 logged steps):
t=5868 A1 deposit critical=power(5%) energy=100
t=5944 A0 process critical=power(4%) energy=100
t=5950 A1 process critical=power(4%) energy=100
t=6054 A0 deposit critical=power(2%) energy=100
t=6084 A1 deposit critical=power(2%) energy=100
t=6162 A0 process critical=power(1%) energy=100
t=6190 A1 process critical=power(0%) energy=100
t=6223 A0 deposit critical=power(0%) energy=100
t=6274 A1 deposit critical=power(0%) energy=100
t=6399 A0 process critical=power(0%) energy=100
t=6485 A1 process critical=power(0%) energy=100
t=6530 A0 deposit critical=power(0%) energy=100
t=6612 A1 deposit critical=power(0%) energy=100
t=6808 A0 gather critical=thermal(0%) energy=100
t=6829 A0 gather critical=thermal(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=23 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 6, 'deposit': 5} bin_action_starts=18 | per-agent A0:12 A1:11
t=1800-3600 log_steps=21 {'process': 5, 'deposit': 6, 'gather': 8, 'noop': 2} bin_action_starts=17 | per-agent A0:11 A1:10
t=3600-5400 log_steps=18 {'process': 5, 'deposit': 5, 'gather': 8} bin_action_starts=17 | per-agent A0:8 A1:10
t=5400-7200 log_steps=20 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 2} bin_action_starts=12 | per-agent A0:11 A1:9
t=0-6844 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 5000:1 6000:1
t=0-6844 gathers in a zone not serving the critical lane at dispatch: 2/26

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=106 A1 move_to critical=thermal(39%) energy=100
t=216 A0 gather critical=thermal(38%) energy=100
t=282 A1 gather critical=thermal(37%) energy=100
t=322 A0 gather critical=thermal(37%) energy=99
t=351 A1 gather critical=thermal(36%) energy=99
t=416 A0 gather critical=thermal(36%) energy=98
t=447 A1 gather critical=thermal(36%) energy=98
t=465 A0 gather critical=thermal(35%) energy=97
t=535 A1 gather critical=thermal(35%) energy=97
t=845 A0 noop critical=thermal(32%) energy=97
t=861 A0 process critical=thermal(31%) energy=99
t=942 A1 noop critical=thermal(31%) energy=99
t=1016 A0 deposit critical=thermal(30%) energy=100
t=1156 A1 process critical=power(31%) energy=100
t=1226 A0 process critical=power(30%) energy=100
t=1285 A1 deposit critical=power(29%) energy=100
t=1388 A0 deposit critical=power(27%) energy=100
t=1458 A1 process critical=power(26%) energy=100
t=1551 A0 process critical=power(25%) energy=100
t=1603 A1 deposit critical=power(24%) energy=100
t=1674 A0 deposit critical=power(23%) energy=100
t=1771 A1 process critical=power(21%) energy=100
t=1857 A0 process critical=power(20%) energy=100
t=1925 A1 deposit critical=power(18%) energy=100
t=1954 A0 deposit critical=power(18%) energy=100
t=2032 A1 process critical=power(17%) energy=100
t=2185 A1 deposit critical=power(14%) energy=100
t=2355 A0 gather critical=power(11%) energy=100
t=2417 A0 gather critical=power(10%) energy=100
t=2487 A1 gather critical=power(9%) energy=100
t=2572 A0 gather critical=power(8%) energy=99
t=2601 A1 gather critical=power(7%) energy=100
t=2652 A0 gather critical=power(7%) energy=99
t=2700 A1 gather critical=power(6%) energy=99
t=2888 A1 gather critical=power(3%) energy=99
t=3057 A0 noop critical=power(0%) energy=91
t=3112 A0 process critical=power(0%) energy=99
t=3221 A1 noop critical=power(0%) energy=93
t=3272 A0 deposit critical=power(0%) energy=100
t=3359 A1 process critical=power(5%) energy=100
t=3381 A0 process critical=power(4%) energy=100
t=3431 A1 deposit critical=power(3%) energy=100
t=3535 A0 deposit critical=power(8%) energy=100
t=3645 A1 process critical=power(12%) energy=100
t=3667 A0 process critical=power(12%) energy=100
t=3688 A1 deposit critical=power(11%) energy=100
t=3751 A1 process critical=power(16%) energy=100
t=3838 A0 deposit critical=power(15%) energy=100
t=3907 A1 deposit critical=power(20%) energy=100
t=3981 A0 process critical=biofilter(22%) energy=100
t=4013 A1 process critical=biofilter(22%) energy=100
t=4096 A0 deposit critical=biofilter(21%) energy=100
t=4196 A1 deposit critical=biofilter(21%) energy=100
t=4554 A0 gather critical=biofilter(19%) energy=100
t=4610 A1 gather critical=biofilter(19%) energy=100
t=4675 A0 gather critical=biofilter(18%) energy=99
t=4787 A1 gather critical=biofilter(18%) energy=99
t=4864 A0 gather critical=biofilter(18%) energy=99
t=4971 A1 gather critical=biofilter(17%) energy=99
t=5030 A0 gather critical=biofilter(17%) energy=98
t=5079 A1 gather critical=biofilter(17%) energy=98
t=5528 A0 noop critical=power(11%) energy=94
t=5575 A1 noop critical=power(10%) energy=100
t=5634 A0 process critical=power(9%) energy=100
t=5738 A1 process critical=power(8%) energy=100
t=5805 A0 deposit critical=power(6%) energy=100
t=5868 A1 deposit critical=power(5%) energy=100
t=5944 A0 process critical=power(4%) energy=100
t=5950 A1 process critical=power(4%) energy=100
t=6054 A0 deposit critical=power(2%) energy=100
t=6084 A1 deposit critical=power(2%) energy=100
t=6162 A0 process critical=power(1%) energy=100
t=6190 A1 process critical=power(0%) energy=100
t=6223 A0 deposit critical=power(0%) energy=100
t=6274 A1 deposit critical=power(0%) energy=100
t=6399 A0 process critical=power(0%) energy=100
t=6485 A1 process critical=power(0%) energy=100
t=6530 A0 deposit critical=power(0%) energy=100
t=6612 A1 deposit critical=power(0%) energy=100
t=6808 A0 gather critical=thermal(0%) energy=100
t=6829 A0 gather critical=thermal(0%) energy=100
