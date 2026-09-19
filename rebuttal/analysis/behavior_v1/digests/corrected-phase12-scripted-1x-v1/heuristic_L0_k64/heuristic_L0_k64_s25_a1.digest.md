## H. HEADER
t=0-12051 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k64/s25_a1 controller=heuristic condition=heuristic_L0_k64 config=level0_1x arm=k64 K=64 jitter_cv=0.5 seed=25
t=0-12051 outcome=loss survival=12051/18000 realized_gap=73.55 cv=0.53 dispatches=164 log_steps=142 deposits(bin)=40
t=0-12051 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-12051 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12051 digest_version=1.1 est_tokens=3270 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=12 B=16 (OBS t=2035) I=100.0
t=3600 20% T=21 P=6 B=14 (OBS t=3563) I=100.0
t=5400 30% T=13 P=15 B=11 (OBS t=5502) I=100.0
t=7200 40% T=8 P=6 B=24 (OBS t=7017) I=100.0
t=9000 50% T=0 P=17 B=20 (OBS t=9050) I=100.0
t=10800 60% T=3 P=8 B=18 (OBS t=10586) I=18.1
t=1 thermal first <= 25% (controller critical= readout)
t=1347 power first <= 25% (controller critical= readout)
t=2423 power first <= 10% (controller critical= readout)
t=3836 biofilter first <= 25% (controller critical= readout)
t=5516 biofilter first <= 10% (controller critical= readout)
t=8148 thermal first <= 10% (controller critical= readout)
t=8960 thermal first <= 0% (controller critical= readout)
t=11896 power first <= 0% (controller critical= readout)
t=9067 integrity first < 100 (99.90)
t=12051 integrity floor 0.00
t=12051 DEATH killing lane (last critical readout): power (0% at t=11896)

## T. TRIP/CYCLE TABLE
t=21-2189 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 986t in 5 spans (long: t=1378-1659)
t=2189-4335 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 964t in 5 spans (long: t=4018-4316)
t=4335-6678 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 1134t in 5 spans (long: t=5763-6031,t=6061-6317,t=6347-6659)
t=6678-8660 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 934t in 5 spans (long: t=8344-8641)
t=8660-10685 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 922t in 5 spans (long: t=10222-10489)
t=10685-12051 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x1 | idle 154t in 1 spans
t=0-12051 A0 SUMMARY cycles=6 gathers/trip={4: 6} zone_lanes={'T': 12, 'P': 8, 'B/T': 4} mean_cycle=2005t idle=5094t (42.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 24, 'noop': 6, 'process': 21, 'deposit': 20}
t=33-2284 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 998t in 5 spans (long: t=1557-1882)
t=2284-4484 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1028t in 5 spans (long: t=3947-4288)
t=4484-6817 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 1175t in 5 spans (long: t=5812-6111,t=6419-6798)
t=6817-9070 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1086t in 5 spans (long: t=8273-8582)
t=9070-11243 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1132t in 5 spans (long: t=10153-10427,t=10861-11224)
t=11243-12051 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-12051 A1 SUMMARY cycles=6 gathers/trip={4: 6} zone_lanes={'T': 8, 'P': 12, 'B/T': 4} mean_cycle=2003t idle=5419t (45.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 24, 'noop': 5, 'process': 20, 'deposit': 20}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=8960 E.2 thermal at 0% (offline) per controller critical= readout | agents: A0 Z2 noop, A1 Z0 noop
t=9067-9880 E.3 integrity 100.0->18.1 (declining)
t=11871-12051 E.4 integrity 18.1->0.0 (declining, until end)
t=11896 E.5 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z3 noop
t=12051 E.6 end of metrics log outcome=loss
t=10617-12051 TERMINAL SEGMENT (last 15 logged steps):
t=10617 A0 deposit critical=thermal(4%) energy=100
t=10664 A1 process critical=thermal(5%) energy=100
t=10702 A1 deposit critical=thermal(5%) energy=100
t=10830 A1 process critical=thermal(5%) energy=100
t=10963 A0 gather critical=thermal(5%) energy=100
t=11017 A1 deposit critical=thermal(5%) energy=100
t=11141 A0 gather critical=power(4%) energy=99
t=11302 A0 gather critical=power(3%) energy=98
t=11365 A0 gather critical=power(3%) energy=97
t=11468 A1 gather critical=power(2%) energy=100
t=11601 A1 gather critical=power(2%) energy=100
t=11675 A1 gather critical=power(1%) energy=99
t=11742 A0 noop critical=power(1%) energy=99
t=11753 A1 gather critical=power(1%) energy=99
t=11896 A0 process critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=21 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 5, 'deposit': 4} bin_action_starts=17 | per-agent A0:11 A1:10
t=1800-3600 log_steps=21 {'deposit': 5, 'process': 6, 'gather': 8, 'noop': 2} bin_action_starts=18 | per-agent A0:11 A1:10
t=3600-5400 log_steps=20 {'deposit': 7, 'process': 5, 'gather': 8} bin_action_starts=17 | per-agent A0:9 A1:11
t=5400-7200 log_steps=24 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 6} bin_action_starts=16 | per-agent A0:13 A1:11
t=7200-9000 log_steps=22 {'gather': 4, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=15 | per-agent A0:11 A1:11
t=9000-10800 log_steps=22 {'gather': 6, 'noop': 2, 'process': 7, 'deposit': 7} bin_action_starts=17 | per-agent A0:11 A1:11
t=10800-12600 log_steps=12 {'process': 2, 'gather': 8, 'deposit': 1, 'noop': 1} bin_action_starts=13 | per-agent A0:6 A1:6
t=0-12051 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 5000:1 6000:1 8000:1 11000:1
t=0-12051 gathers in a zone not serving the critical lane at dispatch: 3/48

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=13 A1 move_to critical=thermal(20%) energy=100
t=204 A0 gather critical=thermal(19%) energy=100
t=250 A1 gather critical=thermal(19%) energy=100
t=346 A0 gather critical=thermal(19%) energy=99
t=377 A1 gather critical=thermal(19%) energy=99
t=517 A0 gather critical=thermal(18%) energy=98
t=602 A1 gather critical=thermal(18%) energy=98
t=665 A0 gather critical=thermal(18%) energy=97
t=756 A1 gather critical=thermal(17%) energy=97
t=1063 A0 noop critical=thermal(16%) energy=100
t=1146 A1 noop critical=thermal(16%) energy=100
t=1177 A0 process critical=thermal(16%) energy=100
t=1253 A1 process critical=thermal(15%) energy=100
t=1274 A0 deposit critical=thermal(15%) energy=100
t=1347 A0 process critical=power(17%) energy=100
t=1393 A1 deposit critical=power(16%) energy=100
t=1434 A0 deposit critical=power(16%) energy=100
t=1526 A1 process critical=power(16%) energy=100
t=1658 A0 process critical=power(15%) energy=100
t=1774 A1 deposit critical=power(14%) energy=100
t=1828 A0 deposit critical=power(14%) energy=100
t=1881 A1 process critical=power(13%) energy=100
t=1916 A0 process critical=power(13%) energy=100
t=1964 A1 deposit critical=power(13%) energy=100
t=2035 A0 deposit critical=power(12%) energy=100
t=2117 A1 process critical=power(12%) energy=100
t=2236 A1 deposit critical=power(11%) energy=100
t=2423 A0 gather critical=power(10%) energy=100
t=2534 A1 gather critical=power(9%) energy=100
t=2617 A0 gather critical=power(9%) energy=100
t=2686 A1 gather critical=power(8%) energy=100
t=2759 A0 gather critical=power(8%) energy=99
t=2802 A1 gather critical=power(8%) energy=99
t=2830 A0 gather critical=power(8%) energy=99
t=2913 A1 gather critical=power(7%) energy=99
t=3231 A0 noop critical=power(5%) energy=99
t=3316 A1 noop critical=power(5%) energy=100
t=3378 A0 process critical=power(4%) energy=100
t=3452 A1 process critical=power(4%) energy=100
t=3467 A0 deposit critical=power(4%) energy=100
t=3563 A0 process critical=power(6%) energy=100
t=3603 A1 deposit critical=power(6%) energy=100
t=3641 A0 deposit critical=power(9%) energy=100
t=3683 A1 process critical=power(11%) energy=100
t=3750 A0 process critical=power(11%) energy=100
t=3792 A1 deposit critical=power(11%) energy=100
t=3836 A0 deposit critical=biofilter(13%) energy=100
t=3916 A1 process critical=biofilter(13%) energy=100
t=3987 A0 process critical=biofilter(13%) energy=100
t=4092 A1 deposit critical=biofilter(13%) energy=100
t=4183 A0 deposit critical=biofilter(13%) energy=100
t=4287 A1 process critical=biofilter(13%) energy=100
t=4382 A1 deposit critical=biofilter(12%) energy=100
t=4612 A0 gather critical=biofilter(12%) energy=100
t=4697 A0 gather critical=biofilter(12%) energy=99
t=4797 A1 gather critical=biofilter(12%) energy=100
t=4832 A0 gather critical=biofilter(12%) energy=99
t=4869 A1 gather critical=biofilter(12%) energy=99
t=4907 A0 gather critical=biofilter(12%) energy=98
t=4979 A1 gather critical=biofilter(11%) energy=99
t=5073 A1 gather critical=biofilter(11%) energy=98
t=5404 A0 noop critical=biofilter(11%) energy=97
t=5502 A1 noop critical=biofilter(11%) energy=95
t=5516 A0 process critical=biofilter(10%) energy=100
t=5609 A1 process critical=biofilter(10%) energy=100
t=5662 A0 deposit critical=biofilter(10%) energy=100
t=5686 A1 deposit critical=biofilter(12%) energy=100
t=5732 A0 process critical=thermal(13%) energy=100
t=5781 A1 process critical=thermal(12%) energy=100
t=5898 A0 deposit critical=thermal(12%) energy=100
t=5967 A1 deposit critical=thermal(12%) energy=100
t=6030 A0 process critical=thermal(11%) energy=100
t=6110 A1 process critical=thermal(11%) energy=100
t=6190 A0 deposit critical=thermal(11%) energy=100
t=6214 A1 deposit critical=thermal(11%) energy=100
t=6316 A0 process critical=power(10%) energy=100
t=6388 A1 process critical=power(10%) energy=100
t=6485 A0 deposit critical=power(9%) energy=100
t=6604 A1 deposit critical=power(8%) energy=100
t=6851 A0 gather critical=power(7%) energy=100
t=6907 A0 gather critical=power(7%) energy=100
t=7017 A1 gather critical=power(6%) energy=100
t=7075 A0 gather critical=power(5%) energy=99
t=7121 A1 gather critical=power(5%) energy=100
t=7168 A0 gather critical=power(5%) energy=99
t=7251 A1 gather critical=power(4%) energy=99
t=7439 A1 gather critical=power(3%) energy=99
t=7586 A0 noop critical=power(2%) energy=92
t=7665 A0 process critical=power(2%) energy=100
t=7717 A0 deposit critical=power(2%) energy=100
t=7844 A1 noop critical=power(4%) energy=100
t=7940 A0 process critical=power(3%) energy=100
t=7995 A1 process critical=power(3%) energy=100
t=8076 A0 deposit critical=power(2%) energy=100
t=8148 A1 deposit critical=thermal(3%) energy=100
t=8188 A0 process critical=thermal(3%) energy=100
t=8242 A1 process critical=thermal(3%) energy=100
t=8258 A0 deposit critical=thermal(3%) energy=100
t=8313 A0 process critical=thermal(3%) energy=100
t=8411 A1 deposit critical=thermal(2%) energy=100
t=8461 A0 deposit critical=thermal(2%) energy=100
t=8581 A1 process critical=thermal(2%) energy=100
t=8729 A1 deposit critical=thermal(1%) energy=100
t=8809 A1 process critical=thermal(1%) energy=100
t=8853 A0 gather critical=thermal(1%) energy=100
t=8881 A1 deposit critical=thermal(1%) energy=100
t=8960 A0 gather critical=thermal(0%) energy=99
t=9114 A0 gather critical=thermal(0%) energy=98
t=9174 A0 gather critical=thermal(0%) energy=97
t=9219 A1 gather critical=thermal(0%) energy=95
t=9413 A1 gather critical=thermal(0%) energy=94
t=9490 A1 gather critical=thermal(0%) energy=93
t=9530 A1 gather critical=thermal(0%) energy=92
t=9623 A0 noop critical=thermal(0%) energy=90
t=9769 A0 process critical=thermal(0%) energy=96
t=9880 A0 deposit critical=thermal(0%) energy=99
t=9915 A0 process critical=thermal(2%) energy=100
t=9971 A1 noop critical=thermal(2%) energy=95
t=10044 A0 deposit critical=thermal(1%) energy=100
t=10122 A1 process critical=thermal(3%) energy=100
t=10191 A0 process critical=thermal(3%) energy=100
t=10284 A1 deposit critical=thermal(2%) energy=100
t=10379 A0 deposit critical=thermal(3%) energy=100
t=10426 A1 process critical=thermal(4%) energy=100
t=10488 A0 process critical=thermal(4%) energy=100
t=10586 A1 deposit critical=thermal(3%) energy=100
t=10617 A0 deposit critical=thermal(4%) energy=100
t=10664 A1 process critical=thermal(5%) energy=100
t=10702 A1 deposit critical=thermal(5%) energy=100
t=10830 A1 process critical=thermal(5%) energy=100
t=10963 A0 gather critical=thermal(5%) energy=100
t=11017 A1 deposit critical=thermal(5%) energy=100
t=11141 A0 gather critical=power(4%) energy=99
t=11302 A0 gather critical=power(3%) energy=98
t=11365 A0 gather critical=power(3%) energy=97
t=11468 A1 gather critical=power(2%) energy=100
t=11601 A1 gather critical=power(2%) energy=100
t=11675 A1 gather critical=power(1%) energy=99
t=11742 A0 noop critical=power(1%) energy=99
t=11753 A1 gather critical=power(1%) energy=99
t=11896 A0 process critical=power(0%) energy=100
