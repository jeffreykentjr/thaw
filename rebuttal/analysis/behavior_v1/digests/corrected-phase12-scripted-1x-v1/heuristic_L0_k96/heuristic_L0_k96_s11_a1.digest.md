## H. HEADER
t=0-8968 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k96/s11_a1 controller=heuristic condition=heuristic_L0_k96 config=level0_1x arm=k96 K=96 jitter_cv=0.5 seed=11
t=0-8968 outcome=loss survival=8968/18000 realized_gap=108.13 cv=0.44 dispatches=83 log_steps=73 deposits(bin)=20
t=0-8968 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-8968 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-8968 digest_version=1.1 est_tokens=2116 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=14 P=15 B=17 (OBS t=1568) I=100.0
t=3600 20% T=20 P=3 B=14 (OBS t=3633) I=100.0
t=5400 30% T=13 P=9 B=10 (OBS t=5566) I=48.2
t=7200 40% T=7 P=9 B=8 (OBS t=7079) I=48.2
t=1 thermal first <= 25% (controller critical= readout)
t=1869 power first <= 25% (controller critical= readout)
t=2453 power first <= 10% (controller critical= readout)
t=4105 power first <= 0% (controller critical= readout)
t=6011 biofilter first <= 25% (controller critical= readout)
t=6011 biofilter first <= 10% (controller critical= readout)
t=6974 thermal first <= 10% (controller critical= readout)
t=4066 integrity first < 100 (99.90)
t=8968 integrity floor 0.00
t=8968 DEATH killing lane (last critical readout): power (0% at t=8868)

## T. TRIP/CYCLE TABLE
t=21-2997 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1606t in 5 spans (long: t=1516-1928,t=1958-2252,t=2282-2732)
t=2997-6164 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1625t in 5 spans (long: t=4531-4827,t=4857-5266,t=5296-5724,t=5754-6145)
t=6164-8968 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x3 | deposit x2 | idle 1055t in 3 spans (long: t=7737-8222,t=8252-8679)
t=0-8968 A0 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=2982t idle=4286t (47.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 11, 'deposit': 10}
t=58-3113 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1579t in 5 spans (long: t=1599-1969,t=1999-2345,t=2375-2838)
t=3113-6457 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1857t in 5 spans (long: t=4671-5124,t=5154-5567,t=5597-6012,t=6042-6438)
t=6457-8968 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x2 | deposit x2 | idle 732t in 2 spans (long: t=7854-8117,t=8147-8616)
t=0-8968 A1 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=2970t idle=4206t (46.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 10, 'deposit': 10}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=4066-4583 E.2 integrity 100.0->48.2 (declining)
t=4105 E.3 power at 0% (offline) per controller critical= readout | agents: A0 route>Z0 move, A1 Z3 noop
t=8486-8968 E.4 integrity 48.2->0.0 (declining, until end)
t=8968 E.5 end of metrics log outcome=loss
t=6974-8968 TERMINAL SEGMENT (last 15 logged steps):
t=6974 A1 gather critical=thermal(8%) energy=99
t=7079 A0 gather critical=thermal(7%) energy=98
t=7146 A1 gather critical=thermal(7%) energy=99
t=7270 A1 gather critical=thermal(7%) energy=98
t=7563 A0 noop critical=thermal(6%) energy=93
t=7706 A0 process critical=power(5%) energy=100
t=7853 A1 noop critical=power(4%) energy=100
t=7986 A0 deposit critical=power(3%) energy=100
t=8116 A1 process critical=power(2%) energy=100
t=8221 A0 process critical=power(2%) energy=100
t=8354 A1 deposit critical=power(1%) energy=100
t=8535 A0 deposit critical=power(0%) energy=100
t=8615 A1 process critical=power(0%) energy=100
t=8678 A0 process critical=power(0%) energy=100
t=8868 A1 deposit critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=15 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 2, 'deposit': 1} bin_action_starts=14 | per-agent A0:8 A1:7
t=1800-3600 log_steps=16 {'deposit': 7, 'process': 6, 'gather': 3} bin_action_starts=11 | per-agent A0:8 A1:8
t=3600-5400 log_steps=16 {'gather': 5, 'noop': 2, 'process': 5, 'deposit': 4} bin_action_starts=12 | per-agent A0:8 A1:8
t=5400-7200 log_steps=14 {'deposit': 4, 'process': 3, 'gather': 7} bin_action_starts=13 | per-agent A0:7 A1:7
t=7200-9000 log_steps=12 {'gather': 1, 'noop': 2, 'process': 5, 'deposit': 4} bin_action_starts=7 | per-agent A0:6 A1:6
t=0-8968 critical-lane priority flips per 1000 ticks: 1000:1 6000:2 7000:1
t=0-8968 gathers in a zone not serving the critical lane at dispatch: 0/24

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=38 A1 move_to critical=thermal(20%) energy=100
t=296 A0 gather critical=thermal(19%) energy=100
t=367 A1 gather critical=thermal(19%) energy=100
t=399 A0 gather critical=thermal(19%) energy=99
t=492 A1 gather critical=thermal(18%) energy=99
t=611 A0 gather critical=thermal(18%) energy=98
t=760 A1 gather critical=thermal(17%) energy=98
t=798 A0 gather critical=thermal(17%) energy=97
t=832 A1 gather critical=thermal(17%) energy=97
t=1251 A0 noop critical=thermal(15%) energy=100
t=1394 A1 noop critical=thermal(15%) energy=100
t=1485 A0 process critical=thermal(14%) energy=100
t=1568 A1 process critical=thermal(14%) energy=100
t=1787 A0 deposit critical=thermal(13%) energy=100
t=1869 A1 deposit critical=power(14%) energy=100
t=1927 A0 process critical=power(13%) energy=100
t=1968 A1 process critical=power(13%) energy=100
t=2069 A0 deposit critical=power(12%) energy=100
t=2172 A1 deposit critical=power(12%) energy=100
t=2251 A0 process critical=power(11%) energy=100
t=2344 A1 process critical=power(11%) energy=100
t=2453 A0 deposit critical=power(10%) energy=100
t=2582 A1 deposit critical=power(9%) energy=100
t=2731 A0 process critical=power(8%) energy=100
t=2837 A1 process critical=power(8%) energy=100
t=2847 A0 deposit critical=power(7%) energy=100
t=3005 A1 deposit critical=power(7%) energy=100
t=3214 A0 gather critical=power(5%) energy=100
t=3273 A0 gather critical=power(5%) energy=100
t=3379 A1 gather critical=power(4%) energy=100
t=3633 A0 gather critical=power(3%) energy=99
t=3727 A1 gather critical=power(2%) energy=100
t=3863 A0 gather critical=power(1%) energy=99
t=3895 A1 gather critical=power(1%) energy=99
t=4105 A1 gather critical=power(0%) energy=99
t=4311 A0 noop critical=power(0%) energy=100
t=4412 A0 process critical=power(0%) energy=100
t=4460 A1 noop critical=power(0%) energy=96
t=4583 A0 deposit critical=power(0%) energy=100
t=4640 A1 process critical=power(3%) energy=100
t=4826 A0 process critical=power(2%) energy=100
t=4898 A1 deposit critical=power(1%) energy=100
t=5027 A0 deposit critical=power(3%) energy=100
t=5123 A1 process critical=power(6%) energy=100
t=5265 A0 process critical=power(5%) energy=100
t=5332 A1 deposit critical=power(4%) energy=100
t=5476 A0 deposit critical=power(7%) energy=100
t=5566 A1 process critical=power(9%) energy=100
t=5723 A0 process critical=power(8%) energy=100
t=5849 A1 deposit critical=power(7%) energy=100
t=5952 A0 deposit critical=power(10%) energy=100
t=6011 A1 process critical=biofilter(10%) energy=100
t=6262 A1 deposit critical=biofilter(9%) energy=100
t=6515 A0 gather critical=biofilter(9%) energy=100
t=6638 A0 gather critical=biofilter(9%) energy=99
t=6758 A1 gather critical=biofilter(8%) energy=100
t=6868 A0 gather critical=biofilter(8%) energy=99
t=6974 A1 gather critical=thermal(8%) energy=99
t=7079 A0 gather critical=thermal(7%) energy=98
t=7146 A1 gather critical=thermal(7%) energy=99
t=7270 A1 gather critical=thermal(7%) energy=98
t=7563 A0 noop critical=thermal(6%) energy=93
t=7706 A0 process critical=power(5%) energy=100
t=7853 A1 noop critical=power(4%) energy=100
t=7986 A0 deposit critical=power(3%) energy=100
t=8116 A1 process critical=power(2%) energy=100
t=8221 A0 process critical=power(2%) energy=100
t=8354 A1 deposit critical=power(1%) energy=100
t=8535 A0 deposit critical=power(0%) energy=100
t=8615 A1 process critical=power(0%) energy=100
t=8678 A0 process critical=power(0%) energy=100
t=8868 A1 deposit critical=power(0%) energy=100
