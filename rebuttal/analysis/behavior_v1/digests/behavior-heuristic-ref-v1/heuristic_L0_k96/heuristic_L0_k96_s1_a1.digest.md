## H. HEADER
t=0-8968 unit_id=behavior-heuristic-ref-v1/heuristic_L0_k96/s1_a1 controller=heuristic condition=heuristic_L0_k96 config=level0_1x arm=k96 K=96 jitter_cv=0.0 seed=1
t=0-8968 outcome=loss survival=8968/18000 realized_gap=103.81 cv=0.38 dispatches=87 log_steps=77 deposits(bin)=22
t=0-8968 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-8968 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-8968 digest_version=1.1 est_tokens=2170 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=16 P=13 B=17 (OBS t=2017) I=100.0
t=3600 20% T=21 P=3 B=14 (OBS t=3553) I=100.0
t=5400 30% T=13 P=10 B=10 (OBS t=5569) I=36.0
t=7200 40% T=8 P=10 B=8 (OBS t=7009) I=36.0
t=1 thermal first <= 25% (controller critical= readout)
t=1729 power first <= 25% (controller critical= readout)
t=2401 power first <= 10% (controller critical= readout)
t=4321 power first <= 0% (controller critical= readout)
t=5665 biofilter first <= 25% (controller critical= readout)
t=5665 biofilter first <= 10% (controller critical= readout)
t=7009 thermal first <= 10% (controller critical= readout)
t=4066 integrity first < 100 (99.90)
t=8968 integrity floor 0.00
t=8968 DEATH killing lane (last critical readout): power (0% at t=8929)

## T. TRIP/CYCLE TABLE
t=21-2997 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1608t in 5 spans (long: t=1472-1826,t=1856-2210,t=2240-2594,t=2624-2978)
t=2997-6069 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1519t in 5 spans (long: t=4633-4898,t=4928-5282,t=5312-5666,t=5696-6050)
t=6069-8970 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x3 | idle 1158t in 4 spans (long: t=7712-8066,t=8096-8450,t=8480-8834)
t=0-8968 A0 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=2983t idle=4285t (47.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 12, 'deposit': 11}
t=117-3093 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1608t in 5 spans (long: t=1568-1922,t=1952-2306,t=2336-2690,t=2720-3074)
t=3093-6165 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1530t in 5 spans (long: t=4718-4994,t=5024-5378,t=5408-5762,t=5792-6146)
t=6165-8970 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x3 | deposit x3 | idle 900t in 3 spans (long: t=8000-8354,t=8384-8738)
t=0-8968 A1 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=2951t idle=4135t (46.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 11, 'deposit': 11}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=4066-4705 E.2 integrity 100.0->36.0 (declining)
t=4321 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=8608-8968 E.4 integrity 36.0->0.0 (declining)
t=8970 E.5 end of metrics log outcome=loss
t=7585-8968 TERMINAL SEGMENT (last 15 logged steps):
t=7585 A0 noop critical=thermal(6%) energy=90
t=7681 A0 process critical=thermal(5%) energy=100
t=7777 A1 noop critical=thermal(5%) energy=100
t=7873 A0 deposit critical=thermal(4%) energy=100
t=7969 A1 process critical=power(4%) energy=100
t=8065 A0 process critical=power(3%) energy=100
t=8161 A1 deposit critical=power(3%) energy=100
t=8257 A0 deposit critical=power(2%) energy=100
t=8353 A1 process critical=power(2%) energy=100
t=8449 A0 process critical=power(1%) energy=100
t=8545 A1 deposit critical=power(0%) energy=100
t=8641 A0 deposit critical=power(0%) energy=100
t=8737 A1 process critical=power(0%) energy=100
t=8833 A0 process critical=power(0%) energy=100
t=8929 A1 deposit critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=16 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 2, 'deposit': 2} bin_action_starts=14 | per-agent A0:8 A1:8
t=1800-3600 log_steps=17 {'process': 6, 'deposit': 6, 'gather': 5} bin_action_starts=13 | per-agent A0:9 A1:8
t=3600-5400 log_steps=15 {'gather': 3, 'noop': 2, 'process': 6, 'deposit': 4} bin_action_starts=11 | per-agent A0:7 A1:8
t=5400-7200 log_steps=14 {'deposit': 4, 'process': 2, 'gather': 8} bin_action_starts=13 | per-agent A0:7 A1:7
t=7200-9000 log_steps=15 {'noop': 2, 'process': 7, 'deposit': 6} bin_action_starts=8 | per-agent A0:8 A1:7
t=0-8968 critical-lane priority flips per 1000 ticks: 1000:1 5000:1 7000:2
t=0-8968 gathers in a zone not serving the critical lane at dispatch: 0/24

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=97 A1 move_to critical=thermal(20%) energy=100
t=193 A0 gather critical=thermal(19%) energy=88
t=289 A1 gather critical=thermal(19%) energy=88
t=385 A0 gather critical=thermal(19%) energy=88
t=481 A1 gather critical=thermal(18%) energy=88
t=577 A0 gather critical=thermal(18%) energy=87
t=673 A1 gather critical=thermal(17%) energy=87
t=769 A0 gather critical=thermal(17%) energy=86
t=865 A1 gather critical=thermal(17%) energy=86
t=1249 A0 noop critical=thermal(15%) energy=92
t=1345 A1 noop critical=thermal(15%) energy=92
t=1441 A0 process critical=thermal(15%) energy=100
t=1537 A1 process critical=thermal(14%) energy=100
t=1633 A0 deposit critical=thermal(14%) energy=100
t=1729 A1 deposit critical=power(14%) energy=100
t=1825 A0 process critical=power(14%) energy=100
t=1921 A1 process critical=power(13%) energy=100
t=2017 A0 deposit critical=power(13%) energy=100
t=2113 A1 deposit critical=power(12%) energy=100
t=2209 A0 process critical=power(11%) energy=100
t=2305 A1 process critical=power(11%) energy=100
t=2401 A0 deposit critical=power(10%) energy=100
t=2497 A1 deposit critical=power(10%) energy=100
t=2593 A0 process critical=power(9%) energy=100
t=2689 A1 process critical=power(8%) energy=100
t=2785 A0 deposit critical=power(8%) energy=100
t=2881 A1 deposit critical=power(7%) energy=100
t=3169 A0 gather critical=power(6%) energy=86
t=3265 A1 gather critical=power(5%) energy=86
t=3361 A0 gather critical=power(4%) energy=86
t=3457 A1 gather critical=power(4%) energy=86
t=3553 A0 gather critical=power(3%) energy=86
t=3649 A1 gather critical=power(3%) energy=86
t=3745 A0 gather critical=power(2%) energy=85
t=3841 A1 gather critical=power(1%) energy=85
t=4321 A0 noop critical=power(0%) energy=100
t=4417 A1 noop critical=power(0%) energy=100
t=4513 A0 process critical=power(0%) energy=100
t=4609 A1 process critical=power(0%) energy=100
t=4705 A0 deposit critical=power(0%) energy=100
t=4801 A1 deposit critical=power(2%) energy=100
t=4897 A0 process critical=power(5%) energy=100
t=4993 A1 process critical=power(4%) energy=100
t=5089 A0 deposit critical=power(4%) energy=100
t=5185 A1 deposit critical=power(6%) energy=100
t=5281 A0 process critical=power(8%) energy=100
t=5377 A1 process critical=power(8%) energy=100
t=5473 A0 deposit critical=power(7%) energy=100
t=5569 A1 deposit critical=power(10%) energy=100
t=5665 A0 process critical=biofilter(10%) energy=100
t=5761 A1 process critical=biofilter(10%) energy=100
t=5857 A0 deposit critical=biofilter(10%) energy=100
t=5953 A1 deposit critical=biofilter(10%) energy=100
t=6337 A0 gather critical=biofilter(9%) energy=81
t=6433 A1 gather critical=biofilter(9%) energy=81
t=6529 A0 gather critical=biofilter(9%) energy=80
t=6625 A1 gather critical=biofilter(9%) energy=80
t=6721 A0 gather critical=biofilter(8%) energy=80
t=6817 A1 gather critical=biofilter(8%) energy=80
t=6913 A0 gather critical=biofilter(8%) energy=79
t=7009 A1 gather critical=thermal(8%) energy=79
t=7585 A0 noop critical=thermal(6%) energy=90
t=7681 A0 process critical=thermal(5%) energy=100
t=7777 A1 noop critical=thermal(5%) energy=100
t=7873 A0 deposit critical=thermal(4%) energy=100
t=7969 A1 process critical=power(4%) energy=100
t=8065 A0 process critical=power(3%) energy=100
t=8161 A1 deposit critical=power(3%) energy=100
t=8257 A0 deposit critical=power(2%) energy=100
t=8353 A1 process critical=power(2%) energy=100
t=8449 A0 process critical=power(1%) energy=100
t=8545 A1 deposit critical=power(0%) energy=100
t=8641 A0 deposit critical=power(0%) energy=100
t=8737 A1 process critical=power(0%) energy=100
t=8833 A0 process critical=power(0%) energy=100
t=8929 A1 deposit critical=power(0%) energy=100
