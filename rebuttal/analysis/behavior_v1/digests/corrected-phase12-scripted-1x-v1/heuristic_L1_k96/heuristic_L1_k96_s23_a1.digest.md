## H. HEADER
t=0-7128 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k96/s23_a1 controller=heuristic condition=heuristic_L1_k96 config=level1_1x arm=k96 K=96 jitter_cv=0.5 seed=23
t=0-7128 outcome=loss survival=7128/18000 realized_gap=94.93 cv=0.65 dispatches=76 log_steps=66 deposits(bin)=16
t=0-7128 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-7128 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-7128 digest_version=1.1 est_tokens=1931 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=9 B=17 (OBS t=2028) I=100.0
t=3600 20% T=21 P=0 B=14 (OBS t=3561) I=52.6
t=5400 30% T=13 P=13 B=10 (OBS t=5522) I=3.8
t=1 thermal first <= 25% (controller critical= readout)
t=1353 power first <= 25% (controller critical= readout)
t=1886 power first <= 10% (controller critical= readout)
t=3132 power first <= 0% (controller critical= readout)
t=5196 biofilter first <= 25% (controller critical= readout)
t=5731 biofilter first <= 10% (controller critical= readout)
t=3127 integrity first < 100 (99.90)
t=7128 integrity floor 0.00
t=7128 DEATH killing lane (last critical readout): power (0% at t=7121)

## T. TRIP/CYCLE TABLE
t=21-2558 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1329t in 5 spans (long: t=1090-1354,t=1632-1996)
t=2558-5281 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1492t in 5 spans (long: t=3859-4162,t=4192-4594,t=4624-4950,t=4980-5262)
t=5281-7128 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x1 | idle 192t in 1 spans
t=0-7128 A0 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=2369t idle=3013t (42.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 9, 'deposit': 8}
t=221-2711 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1119t in 5 spans (long: t=1614-1887,t=2158-2506)
t=2711-5348 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1225t in 5 spans (long: t=4135-4458,t=4488-4831,t=4861-5197)
t=5348-7128 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x1 | idle 217t in 1 spans
t=0-7128 A1 SUMMARY cycles=3 gathers/trip={4: 3} zone_lanes={'T': 4, 'P': 4, 'B/T': 4} mean_cycle=2302t idle=2762t (38.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 12, 'noop': 3, 'process': 9, 'deposit': 8}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=3127-4088 E.2 integrity 100.0->3.8 (declining)
t=3132 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=7090-7128 E.4 integrity 3.8->0.0 (declining, until end)
t=7128 E.5 end of metrics log outcome=loss
t=5083-7128 TERMINAL SEGMENT (last 15 logged steps):
t=5083 A0 deposit critical=power(10%) energy=100
t=5196 A1 process critical=biofilter(11%) energy=100
t=5262 A1 deposit critical=biofilter(11%) energy=100
t=5731 A0 gather critical=biofilter(10%) energy=100
t=5874 A1 gather critical=power(10%) energy=100
t=5987 A0 gather critical=power(9%) energy=99
t=6169 A1 gather critical=power(7%) energy=99
t=6278 A0 gather critical=power(6%) energy=99
t=6324 A1 gather critical=power(6%) energy=99
t=6325 A0 gather critical=power(6%) energy=98
t=6461 A1 gather critical=power(5%) energy=98
t=6815 A0 noop critical=power(2%) energy=90
t=6904 A1 noop critical=power(1%) energy=94
t=7007 A0 process critical=power(1%) energy=100
t=7121 A1 process critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=18 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 3, 'deposit': 3} bin_action_starts=15 | per-agent A0:10 A1:8
t=1800-3600 log_steps=19 {'process': 5, 'deposit': 5, 'gather': 8, 'noop': 1} bin_action_starts=16 | per-agent A0:9 A1:10
t=3600-5400 log_steps=17 {'process': 8, 'noop': 1, 'deposit': 8} bin_action_starts=11 | per-agent A0:8 A1:9
t=5400-7200 log_steps=12 {'gather': 8, 'noop': 2, 'process': 2} bin_action_starts=12 | per-agent A0:6 A1:6
t=0-7128 critical-lane priority flips per 1000 ticks: 1000:1 5000:2
t=0-7128 gathers in a zone not serving the critical lane at dispatch: 7/24

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=201 A1 move_to critical=thermal(19%) energy=100
t=244 A0 gather critical=thermal(19%) energy=100
t=356 A0 gather critical=thermal(19%) energy=99
t=439 A1 gather critical=thermal(18%) energy=100
t=493 A0 gather critical=thermal(18%) energy=98
t=561 A1 gather critical=thermal(18%) energy=99
t=632 A0 gather critical=thermal(18%) energy=97
t=723 A1 gather critical=thermal(17%) energy=98
t=983 A1 gather critical=thermal(16%) energy=97
t=1089 A0 noop critical=thermal(16%) energy=98
t=1353 A0 process critical=power(14%) energy=100
t=1452 A1 noop critical=power(13%) energy=93
t=1536 A0 deposit critical=power(13%) energy=100
t=1583 A1 process critical=power(12%) energy=100
t=1601 A0 process critical=power(12%) energy=100
t=1691 A1 deposit critical=power(11%) energy=100
t=1777 A0 deposit critical=power(11%) energy=100
t=1886 A1 process critical=power(10%) energy=100
t=1995 A0 process critical=power(9%) energy=100
t=2028 A1 deposit critical=power(9%) energy=100
t=2087 A0 deposit critical=power(8%) energy=100
t=2127 A1 process critical=power(8%) energy=100
t=2268 A0 process critical=power(7%) energy=100
t=2356 A1 deposit critical=power(6%) energy=100
t=2455 A0 deposit critical=power(5%) energy=100
t=2505 A1 process critical=power(5%) energy=100
t=2603 A1 deposit critical=power(4%) energy=100
t=2806 A0 gather critical=power(3%) energy=100
t=2827 A0 gather critical=power(2%) energy=100
t=2935 A1 gather critical=power(2%) energy=100
t=2987 A0 gather critical=power(1%) energy=99
t=3055 A1 gather critical=power(1%) energy=100
t=3132 A0 gather critical=power(0%) energy=99
t=3204 A1 gather critical=power(0%) energy=99
t=3452 A1 gather critical=power(0%) energy=99
t=3561 A0 noop critical=power(0%) energy=93
t=3740 A0 process critical=power(0%) energy=100
t=3983 A1 noop critical=power(0%) energy=100
t=4088 A0 deposit critical=power(0%) energy=100
t=4104 A1 process critical=power(3%) energy=100
t=4161 A0 process critical=power(2%) energy=100
t=4235 A1 deposit critical=power(2%) energy=100
t=4371 A0 deposit critical=power(4%) energy=100
t=4457 A1 process critical=power(6%) energy=100
t=4593 A0 process critical=power(5%) energy=100
t=4699 A1 deposit critical=power(4%) energy=100
t=4735 A0 deposit critical=power(7%) energy=100
t=4830 A1 process critical=power(9%) energy=100
t=4949 A0 process critical=power(8%) energy=100
t=5061 A1 deposit critical=power(7%) energy=100
t=5083 A0 deposit critical=power(10%) energy=100
t=5196 A1 process critical=biofilter(11%) energy=100
t=5262 A1 deposit critical=biofilter(11%) energy=100
t=5731 A0 gather critical=biofilter(10%) energy=100
t=5874 A1 gather critical=power(10%) energy=100
t=5987 A0 gather critical=power(9%) energy=99
t=6169 A1 gather critical=power(7%) energy=99
t=6278 A0 gather critical=power(6%) energy=99
t=6324 A1 gather critical=power(6%) energy=99
t=6325 A0 gather critical=power(6%) energy=98
t=6461 A1 gather critical=power(5%) energy=98
t=6815 A0 noop critical=power(2%) energy=90
t=6904 A1 noop critical=power(1%) energy=94
t=7007 A0 process critical=power(1%) energy=100
t=7121 A1 process critical=power(0%) energy=100
