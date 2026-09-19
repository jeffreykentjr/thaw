## H. HEADER
t=0-7128 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k64/s1_a1 controller=heuristic condition=heuristic_L1_k64 config=level1_1x arm=k64 K=64 jitter_cv=0.5 seed=1
t=0-7128 outcome=loss survival=7128/18000 realized_gap=72.59 cv=0.67 dispatches=99 log_steps=87 deposits(bin)=24
t=0-7128 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-7128 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-7128 digest_version=1.1 est_tokens=2210 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=25 P=9 B=16 (OBS t=2032) I=100.0
t=3600 20% T=21 P=4 B=14 (OBS t=3535) I=85.4
t=5400 30% T=13 P=6 B=11 (OBS t=5507) I=85.4
t=1 thermal first <= 25% (controller critical= readout)
t=1156 power first <= 25% (controller critical= readout)
t=1857 power first <= 10% (controller critical= readout)
t=3112 power first <= 0% (controller critical= readout)
t=4196 biofilter first <= 25% (controller critical= readout)
t=3127 integrity first < 100 (99.90)
t=7128 integrity floor 0.00
t=7128 DEATH killing lane (last critical readout): power (0% at t=7115)

## T. TRIP/CYCLE TABLE
t=21-2118 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1117t in 4 spans (long: t=892-1227,t=1257-1552,t=1582-1858)
t=2118-4266 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1055t in 5 spans (long: t=3412-3668,t=3698-3982)
t=4266-6605 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 848t in 5 spans (long: t=5665-5945)
t=6605-7128 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-7128 A0 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'T': 4, 'P': 8, 'B/T': 4} mean_cycle=1777t idle=3020t (42.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 16, 'noop': 3, 'process': 12, 'deposit': 12}
t=126-2276 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1194t in 5 spans (long: t=1187-1459,t=1489-1772)
t=2276-4284 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 923t in 5 spans (long: t=3390-3646)
t=4284-6695 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 891t in 5 spans (long: t=6221-6486)
t=6695-7128 A1.C4 Z0>Z3 150t | gather x3 Z3(P)x3
t=0-7128 A1 SUMMARY cycles=4 gathers/trip={3: 1, 4: 3} zone_lanes={'T': 4, 'P': 7, 'B/T': 4} mean_cycle=1750t idle=3114t (43.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 15, 'noop': 3, 'process': 12, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=3112 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 route>Z0 move
t=3127-3272 E.3 integrity 100.0->85.4 (declining)
t=6274-7128 E.4 integrity 85.4->0.0 (declining, until end)
t=7128 E.5 end of metrics log outcome=loss
t=6162-7128 TERMINAL SEGMENT (last 15 logged steps):
t=6162 A0 process critical=power(1%) energy=100
t=6190 A1 process critical=power(1%) energy=100
t=6223 A0 deposit critical=power(0%) energy=100
t=6274 A1 deposit critical=power(0%) energy=100
t=6399 A0 process critical=power(0%) energy=100
t=6485 A1 process critical=power(0%) energy=100
t=6530 A0 deposit critical=power(0%) energy=100
t=6612 A1 deposit critical=power(0%) energy=100
t=6808 A0 gather critical=power(0%) energy=100
t=6829 A0 gather critical=power(0%) energy=100
t=6882 A1 gather critical=power(0%) energy=100
t=6919 A0 gather critical=power(0%) energy=99
t=6960 A1 gather critical=power(0%) energy=100
t=7047 A0 gather critical=power(0%) energy=99
t=7115 A1 gather critical=power(0%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=23 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 6, 'deposit': 5} bin_action_starts=18 | per-agent A0:12 A1:11
t=1800-3600 log_steps=21 {'process': 5, 'deposit': 6, 'gather': 8, 'noop': 2} bin_action_starts=17 | per-agent A0:11 A1:10
t=3600-5400 log_steps=18 {'process': 5, 'deposit': 5, 'gather': 8} bin_action_starts=17 | per-agent A0:8 A1:10
t=5400-7200 log_steps=25 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 7} bin_action_starts=17 | per-agent A0:13 A1:12
t=0-7128 critical-lane priority flips per 1000 ticks: 1000:1 4000:2
t=0-7128 gathers in a zone not serving the critical lane at dispatch: 4/31

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=106 A1 move_to critical=thermal(20%) energy=100
t=216 A0 gather critical=thermal(19%) energy=100
t=282 A1 gather critical=thermal(19%) energy=100
t=322 A0 gather critical=thermal(19%) energy=99
t=351 A1 gather critical=thermal(19%) energy=99
t=416 A0 gather critical=thermal(18%) energy=98
t=447 A1 gather critical=thermal(18%) energy=98
t=465 A0 gather critical=thermal(18%) energy=97
t=535 A1 gather critical=thermal(18%) energy=97
t=845 A0 noop critical=thermal(17%) energy=97
t=861 A0 process critical=thermal(17%) energy=99
t=942 A1 noop critical=thermal(16%) energy=99
t=1016 A0 deposit critical=thermal(16%) energy=100
t=1156 A1 process critical=power(16%) energy=100
t=1226 A0 process critical=power(15%) energy=100
t=1285 A1 deposit critical=power(15%) energy=100
t=1388 A0 deposit critical=power(14%) energy=100
t=1458 A1 process critical=power(13%) energy=100
t=1551 A0 process critical=power(13%) energy=100
t=1603 A1 deposit critical=power(12%) energy=100
t=1674 A0 deposit critical=power(12%) energy=100
t=1771 A1 process critical=power(11%) energy=100
t=1857 A0 process critical=power(10%) energy=100
t=1925 A1 deposit critical=power(10%) energy=100
t=1954 A0 deposit critical=power(9%) energy=100
t=2032 A1 process critical=power(9%) energy=100
t=2185 A1 deposit critical=power(8%) energy=100
t=2355 A0 gather critical=power(6%) energy=100
t=2417 A0 gather critical=power(6%) energy=100
t=2487 A1 gather critical=power(5%) energy=100
t=2572 A0 gather critical=power(4%) energy=99
t=2601 A1 gather critical=power(4%) energy=100
t=2652 A0 gather critical=power(4%) energy=99
t=2700 A1 gather critical=power(3%) energy=99
t=2888 A1 gather critical=power(2%) energy=99
t=3057 A0 noop critical=power(1%) energy=91
t=3112 A0 process critical=power(0%) energy=99
t=3221 A1 noop critical=power(0%) energy=93
t=3272 A0 deposit critical=power(0%) energy=100
t=3359 A1 process critical=power(2%) energy=100
t=3381 A0 process critical=power(2%) energy=100
t=3431 A1 deposit critical=power(2%) energy=100
t=3535 A0 deposit critical=power(4%) energy=100
t=3645 A1 process critical=power(6%) energy=100
t=3667 A0 process critical=power(6%) energy=100
t=3688 A1 deposit critical=power(6%) energy=100
t=3751 A1 process critical=power(8%) energy=100
t=3838 A0 deposit critical=power(7%) energy=100
t=3907 A1 deposit critical=power(10%) energy=100
t=3981 A0 process critical=power(12%) energy=100
t=4013 A1 process critical=power(12%) energy=100
t=4096 A0 deposit critical=power(11%) energy=100
t=4196 A1 deposit critical=biofilter(13%) energy=100
t=4554 A0 gather critical=biofilter(12%) energy=100
t=4610 A1 gather critical=biofilter(12%) energy=100
t=4675 A0 gather critical=biofilter(12%) energy=99
t=4787 A1 gather critical=biofilter(12%) energy=99
t=4864 A0 gather critical=power(11%) energy=99
t=4971 A1 gather critical=power(10%) energy=99
t=5030 A0 gather critical=power(10%) energy=98
t=5079 A1 gather critical=power(10%) energy=98
t=5528 A0 noop critical=power(6%) energy=94
t=5575 A1 noop critical=power(6%) energy=100
t=5634 A0 process critical=power(5%) energy=100
t=5738 A1 process critical=power(4%) energy=100
t=5805 A0 deposit critical=power(4%) energy=100
t=5868 A1 deposit critical=power(3%) energy=100
t=5944 A0 process critical=power(3%) energy=100
t=5950 A1 process critical=power(3%) energy=100
t=6054 A0 deposit critical=power(2%) energy=100
t=6084 A1 deposit critical=power(2%) energy=100
t=6162 A0 process critical=power(1%) energy=100
t=6190 A1 process critical=power(1%) energy=100
t=6223 A0 deposit critical=power(0%) energy=100
t=6274 A1 deposit critical=power(0%) energy=100
t=6399 A0 process critical=power(0%) energy=100
t=6485 A1 process critical=power(0%) energy=100
t=6530 A0 deposit critical=power(0%) energy=100
t=6612 A1 deposit critical=power(0%) energy=100
t=6808 A0 gather critical=power(0%) energy=100
t=6829 A0 gather critical=power(0%) energy=100
t=6882 A1 gather critical=power(0%) energy=100
t=6919 A0 gather critical=power(0%) energy=99
t=6960 A1 gather critical=power(0%) energy=100
t=7047 A0 gather critical=power(0%) energy=99
t=7115 A1 gather critical=power(0%) energy=99
