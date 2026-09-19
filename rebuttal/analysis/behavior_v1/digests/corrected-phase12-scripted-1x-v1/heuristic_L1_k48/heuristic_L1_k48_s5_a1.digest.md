## H. HEADER
t=0-10130 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k48/s5_a1 controller=heuristic condition=heuristic_L1_k48 config=level1_1x arm=k48 K=48 jitter_cv=0.5 seed=5
t=0-10130 outcome=loss survival=10130/18000 realized_gap=61.64 cv=0.77 dispatches=162 log_steps=140 deposits(bin)=40
t=0-10130 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-10130 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-10130 digest_version=1.1 est_tokens=3058 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=9 B=17 (OBS t=2020) I=100.0
t=3600 20% T=21 P=12 B=14 (OBS t=3527) I=100.0
t=5400 30% T=13 P=4 B=22 (OBS t=5570) I=100.0
t=7200 40% T=8 P=0 B=24 (OBS t=7051) I=7.7
t=9000 50% T=6 P=8 B=20 (OBS t=9033) I=7.7
t=1 thermal first <= 25% (controller critical= readout)
t=1095 power first <= 25% (controller critical= readout)
t=2118 power first <= 10% (controller critical= readout)
t=3774 biofilter first <= 25% (controller critical= readout)
t=6086 power first <= 0% (controller critical= readout)
t=7323 thermal first <= 10% (controller critical= readout)
t=6129 integrity first < 100 (99.90)
t=10130 integrity floor 0.00
t=10130 DEATH killing lane (last critical readout): power (2% at t=9814)

## T. TRIP/CYCLE TABLE
t=21-1915 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 889t in 5 spans
t=1915-3817 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 860t in 5 spans
t=3817-5777 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 813t in 5 spans (long: t=5283-5571)
t=5777-7664 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 643t in 5 spans
t=7664-9284 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 769t in 5 spans (long: t=8731-8996)
t=9284-10130 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-10130 A0 SUMMARY cycles=6 gathers/trip={4: 6} zone_lanes={'T': 8, 'P': 12, 'B/T': 4} mean_cycle=1685t idle=3974t (39.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 24, 'noop': 5, 'process': 20, 'deposit': 20}
t=41-1940 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 865t in 5 spans
t=1940-3919 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 869t in 5 spans (long: t=3456-3775)
t=3919-5778 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 689t in 5 spans (long: t=5362-5625)
t=5778-7708 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 609t in 5 spans
t=7708-9310 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 637t in 5 spans
t=9310-10130 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-10130 A1 SUMMARY cycles=6 gathers/trip={4: 6} zone_lanes={'T': 8, 'P': 12, 'B/T': 4} mean_cycle=1682t idle=3669t (36.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 24, 'noop': 5, 'process': 20, 'deposit': 20}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=6086 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 move
t=6129-7051 E.3 integrity 100.0->7.7 (declining)
t=10053-10130 E.4 integrity 7.7->0.0 (declining, until end)
t=10130 E.5 end of metrics log outcome=loss
t=9033-10130 TERMINAL SEGMENT (last 15 logged steps):
t=9033 A1 process critical=thermal(6%) energy=100
t=9067 A0 deposit critical=thermal(6%) energy=100
t=9079 A1 deposit critical=thermal(7%) energy=100
t=9125 A0 process critical=power(7%) energy=100
t=9158 A1 process critical=power(7%) energy=100
t=9212 A0 deposit critical=power(7%) energy=100
t=9229 A1 deposit critical=power(7%) energy=100
t=9481 A0 gather critical=power(5%) energy=100
t=9497 A1 gather critical=power(4%) energy=100
t=9558 A0 gather critical=power(4%) energy=100
t=9613 A1 gather critical=power(4%) energy=100
t=9697 A0 gather critical=power(3%) energy=99
t=9740 A1 gather critical=power(3%) energy=99
t=9783 A0 gather critical=power(2%) energy=99
t=9814 A1 gather critical=power(2%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=28 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:14 A1:14
t=1800-3600 log_steps=23 {'gather': 8, 'noop': 2, 'process': 7, 'deposit': 6} bin_action_starts=19 | per-agent A0:12 A1:11
t=3600-5400 log_steps=23 {'deposit': 6, 'process': 7, 'gather': 8, 'noop': 2} bin_action_starts=19 | per-agent A0:11 A1:12
t=5400-7200 log_steps=22 {'deposit': 6, 'process': 6, 'gather': 8, 'noop': 2} bin_action_starts=18 | per-agent A0:11 A1:11
t=7200-9000 log_steps=29 {'deposit': 10, 'process': 9, 'gather': 8, 'noop': 2} bin_action_starts=21 | per-agent A0:15 A1:14
t=9000-10800 log_steps=15 {'process': 3, 'deposit': 4, 'gather': 8} bin_action_starts=15 | per-agent A0:7 A1:8
t=0-10130 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 4000:1 7000:1 9000:1
t=0-10130 gathers in a zone not serving the critical lane at dispatch: 0/48

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=21 A1 move_to critical=thermal(20%) energy=100
t=226 A0 gather critical=thermal(19%) energy=100
t=279 A1 gather critical=thermal(19%) energy=100
t=360 A0 gather critical=thermal(19%) energy=99
t=396 A1 gather critical=thermal(19%) energy=99
t=454 A0 gather critical=thermal(18%) energy=98
t=495 A1 gather critical=thermal(18%) energy=98
t=525 A0 gather critical=thermal(18%) energy=97
t=576 A1 gather critical=thermal(18%) energy=97
t=886 A0 noop critical=thermal(17%) energy=100
t=935 A1 noop critical=thermal(16%) energy=100
t=969 A0 process critical=thermal(16%) energy=100
t=1021 A1 process critical=thermal(16%) energy=100
t=1056 A0 deposit critical=thermal(16%) energy=100
t=1095 A1 deposit critical=power(16%) energy=100
t=1135 A0 process critical=power(16%) energy=100
t=1232 A1 process critical=power(15%) energy=100
t=1281 A0 deposit critical=power(15%) energy=100
t=1333 A1 deposit critical=power(14%) energy=100
t=1397 A0 process critical=power(14%) energy=100
t=1493 A1 process critical=power(13%) energy=100
t=1536 A0 deposit critical=power(13%) energy=100
t=1569 A1 deposit critical=power(12%) energy=100
t=1676 A0 process critical=power(12%) energy=100
t=1689 A1 process critical=power(11%) energy=100
t=1728 A0 deposit critical=power(11%) energy=100
t=1792 A1 deposit critical=power(11%) energy=100
t=2118 A0 gather critical=power(8%) energy=100
t=2171 A1 gather critical=power(8%) energy=100
t=2226 A0 gather critical=power(7%) energy=100
t=2264 A1 gather critical=power(7%) energy=100
t=2343 A0 gather critical=power(6%) energy=99
t=2427 A1 gather critical=power(6%) energy=99
t=2476 A0 gather critical=power(5%) energy=99
t=2513 A1 gather critical=power(5%) energy=99
t=2817 A0 noop critical=power(2%) energy=92
t=2857 A0 process critical=power(2%) energy=98
t=2910 A1 noop critical=power(2%) energy=97
t=2957 A0 deposit critical=power(1%) energy=100
t=3005 A1 process critical=power(4%) energy=100
t=3007 A0 process critical=power(4%) energy=100
t=3097 A1 deposit critical=power(3%) energy=100
t=3150 A0 deposit critical=power(6%) energy=100
t=3177 A1 process critical=power(9%) energy=100
t=3249 A0 process critical=power(8%) energy=100
t=3304 A1 deposit critical=power(8%) energy=100
t=3352 A0 deposit critical=power(10%) energy=100
t=3425 A1 process critical=power(13%) energy=100
t=3527 A0 process critical=power(12%) energy=100
t=3588 A1 deposit critical=power(11%) energy=100
t=3674 A0 deposit critical=power(14%) energy=100
t=3774 A1 process critical=biofilter(13%) energy=100
t=3832 A1 deposit critical=biofilter(13%) energy=100
t=4100 A0 gather critical=biofilter(13%) energy=100
t=4162 A0 gather critical=biofilter(13%) energy=99
t=4269 A1 gather critical=biofilter(13%) energy=100
t=4330 A0 gather critical=biofilter(13%) energy=99
t=4396 A1 gather critical=biofilter(12%) energy=99
t=4456 A0 gather critical=biofilter(12%) energy=98
t=4463 A1 gather critical=biofilter(12%) energy=99
t=4496 A1 gather critical=biofilter(12%) energy=98
t=4824 A0 noop critical=power(10%) energy=90
t=4878 A0 process critical=power(10%) energy=98
t=4949 A1 noop critical=power(9%) energy=92
t=5003 A0 deposit critical=power(9%) energy=100
t=5081 A1 process critical=power(8%) energy=100
t=5127 A0 process critical=power(8%) energy=100
t=5160 A1 deposit critical=power(8%) energy=100
t=5218 A0 deposit critical=power(7%) energy=100
t=5229 A1 process critical=power(7%) energy=100
t=5252 A0 process critical=power(7%) energy=100
t=5276 A1 deposit critical=power(7%) energy=100
t=5331 A1 process critical=power(6%) energy=100
t=5429 A0 deposit critical=power(6%) energy=100
t=5495 A1 deposit critical=power(5%) energy=100
t=5570 A0 process critical=power(4%) energy=100
t=5624 A1 process critical=power(4%) energy=100
t=5679 A0 deposit critical=power(4%) energy=100
t=5716 A1 deposit critical=power(3%) energy=100
t=6001 A0 gather critical=power(1%) energy=100
t=6086 A1 gather critical=power(0%) energy=100
t=6127 A0 gather critical=power(0%) energy=100
t=6200 A1 gather critical=power(0%) energy=100
t=6295 A0 gather critical=power(0%) energy=99
t=6343 A1 gather critical=power(0%) energy=99
t=6417 A0 gather critical=power(0%) energy=99
t=6461 A1 gather critical=power(0%) energy=99
t=6792 A0 noop critical=power(0%) energy=100
t=6873 A1 noop critical=power(0%) energy=100
t=6913 A0 process critical=power(0%) energy=100
t=6939 A1 process critical=power(0%) energy=100
t=7051 A0 deposit critical=power(0%) energy=100
t=7109 A1 deposit critical=power(3%) energy=100
t=7167 A0 process critical=power(5%) energy=100
t=7168 A1 process critical=power(5%) energy=100
t=7269 A0 deposit critical=power(4%) energy=100
t=7323 A1 deposit critical=thermal(7%) energy=100
t=7334 A0 process critical=thermal(6%) energy=100
t=7361 A1 process critical=thermal(6%) energy=100
t=7374 A0 deposit critical=thermal(6%) energy=100
t=7397 A0 process critical=thermal(6%) energy=100
t=7473 A1 deposit critical=thermal(6%) energy=100
t=7516 A0 deposit critical=thermal(6%) energy=100
t=7591 A1 process critical=thermal(6%) energy=100
t=7656 A1 deposit critical=thermal(5%) energy=100
t=7821 A0 gather critical=thermal(5%) energy=100
t=7843 A0 gather critical=thermal(5%) energy=99
t=7921 A1 gather critical=thermal(4%) energy=100
t=7971 A0 gather critical=thermal(4%) energy=98
t=8019 A1 gather critical=thermal(4%) energy=99
t=8103 A0 gather critical=thermal(4%) energy=97
t=8108 A1 gather critical=thermal(4%) energy=98
t=8188 A1 gather critical=thermal(3%) energy=97
t=8375 A0 noop critical=thermal(3%) energy=92
t=8460 A0 process critical=thermal(2%) energy=100
t=8533 A1 noop critical=thermal(2%) energy=100
t=8554 A0 deposit critical=thermal(2%) energy=100
t=8661 A1 process critical=thermal(4%) energy=100
t=8700 A0 process critical=thermal(3%) energy=100
t=8719 A1 deposit critical=thermal(3%) energy=100
t=8764 A1 process critical=thermal(4%) energy=100
t=8835 A0 deposit critical=thermal(4%) energy=100
t=8922 A1 deposit critical=thermal(6%) energy=100
t=8995 A0 process critical=thermal(6%) energy=100
t=9033 A1 process critical=thermal(6%) energy=100
t=9067 A0 deposit critical=thermal(6%) energy=100
t=9079 A1 deposit critical=thermal(7%) energy=100
t=9125 A0 process critical=power(7%) energy=100
t=9158 A1 process critical=power(7%) energy=100
t=9212 A0 deposit critical=power(7%) energy=100
t=9229 A1 deposit critical=power(7%) energy=100
t=9481 A0 gather critical=power(5%) energy=100
t=9497 A1 gather critical=power(4%) energy=100
t=9558 A0 gather critical=power(4%) energy=100
t=9613 A1 gather critical=power(4%) energy=100
t=9697 A0 gather critical=power(3%) energy=99
t=9740 A1 gather critical=power(3%) energy=99
t=9783 A0 gather critical=power(2%) energy=99
t=9814 A1 gather critical=power(2%) energy=99
