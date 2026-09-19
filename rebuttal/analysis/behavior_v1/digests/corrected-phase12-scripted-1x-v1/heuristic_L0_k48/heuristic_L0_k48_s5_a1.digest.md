## H. HEADER
t=0-16122 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k48/s5_a1 controller=heuristic condition=heuristic_L0_k48 config=level0_1x arm=k48 K=48 jitter_cv=0.5 seed=5
t=0-16122 outcome=loss survival=16122/18000 realized_gap=56.81 cv=0.67 dispatches=284 log_steps=246 deposits(bin)=72
t=0-16122 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-16122 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-16122 digest_version=1.1 est_tokens=4757 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=17 (OBS t=2020) I=100.0
t=3600 20% T=21 P=18 B=14 (OBS t=3527) I=100.0
t=5400 30% T=13 P=15 B=22 (OBS t=5570) I=100.0
t=7200 40% T=12 P=6 B=24 (OBS t=7051) I=100.0
t=9000 50% T=10 P=14 B=20 (OBS t=9033) I=61.6
t=10800 60% T=12 P=7 B=17 (OBS t=11039) I=61.6
t=12600 70% T=6 P=18 B=14 (OBS t=12514) I=61.6
t=14400 80% T=8 P=6 B=11 (OBS t=14540) I=61.6
t=1 thermal first <= 25% (controller critical= readout)
t=1135 power first <= 25% (controller critical= readout)
t=2427 power first <= 10% (controller critical= readout)
t=3352 biofilter first <= 25% (controller critical= readout)
t=7971 power first <= 0% (controller critical= readout)
t=8995 thermal first <= 10% (controller critical= readout)
t=7968 integrity first < 100 (99.90)
t=16122 integrity floor 0.00
t=16122 DEATH killing lane (last critical readout): power (0% at t=16078)

## T. TRIP/CYCLE TABLE
t=21-1915 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 889t in 5 spans
t=1915-3817 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 860t in 5 spans
t=3817-5777 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 813t in 5 spans (long: t=5283-5571)
t=5777-7417 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 584t in 5 spans
t=7417-9053 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 637t in 4 spans (long: t=8406-8662)
t=9053-10386 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 688t in 5 spans
t=10386-11898 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 572t in 5 spans
t=11898-13731 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 867t in 5 spans
t=13731-15055 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 609t in 5 spans
t=15055-16122 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-16122 A0 SUMMARY cycles=10 gathers/trip={4: 10} zone_lanes={'T': 20, 'P': 16, 'B/T': 4} mean_cycle=1610t idle=6519t (40.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 40, 'noop': 10, 'process': 36, 'deposit': 36}
t=41-1940 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 865t in 5 spans
t=1940-3919 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 869t in 5 spans (long: t=3456-3775)
t=3919-5778 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 689t in 5 spans (long: t=5362-5625)
t=5778-7536 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 702t in 5 spans
t=7536-9178 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 684t in 5 spans (long: t=8731-8996)
t=9178-10558 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 721t in 5 spans
t=10558-12095 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 628t in 5 spans
t=12095-13799 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 814t in 5 spans
t=13799-15149 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 603t in 5 spans
t=15149-16122 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-16122 A1 SUMMARY cycles=10 gathers/trip={4: 10} zone_lanes={'T': 20, 'P': 16, 'B/T': 4} mean_cycle=1608t idle=6575t (40.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 40, 'noop': 10, 'process': 36, 'deposit': 36}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=7968-8351 E.2 integrity 100.0->61.6 (declining)
t=7971 E.3 power at 0% (offline) per controller critical= readout | agents: A0 route>Z0 move, A1 Z3 noop
t=15506-16122 E.4 integrity 61.6->0.0 (declining, until end)
t=16122 E.5 end of metrics log outcome=loss
t=14926-16122 TERMINAL SEGMENT (last 15 logged steps):
t=14926 A0 process critical=power(4%) energy=100
t=14965 A1 deposit critical=power(3%) energy=100
t=14980 A0 deposit critical=power(3%) energy=100
t=14981 A1 process critical=power(3%) energy=100
t=15065 A1 deposit critical=power(3%) energy=100
t=15256 A0 gather critical=power(2%) energy=100
t=15347 A1 gather critical=power(1%) energy=100
t=15437 A0 gather critical=power(0%) energy=100
t=15503 A1 gather critical=power(0%) energy=100
t=15542 A0 gather critical=power(0%) energy=99
t=15566 A1 gather critical=power(0%) energy=99
t=15605 A0 gather critical=power(0%) energy=99
t=15694 A1 gather critical=power(0%) energy=99
t=16004 A0 noop critical=power(0%) energy=94
t=16078 A1 noop critical=power(0%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=28 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:14 A1:14
t=1800-3600 log_steps=23 {'gather': 8, 'noop': 2, 'process': 7, 'deposit': 6} bin_action_starts=19 | per-agent A0:12 A1:11
t=3600-5400 log_steps=23 {'deposit': 6, 'process': 7, 'gather': 8, 'noop': 2} bin_action_starts=19 | per-agent A0:11 A1:12
t=5400-7200 log_steps=26 {'deposit': 8, 'process': 8, 'gather': 8, 'noop': 2} bin_action_starts=20 | per-agent A0:13 A1:13
t=7200-9000 log_steps=29 {'deposit': 10, 'process': 9, 'gather': 8, 'noop': 2} bin_action_starts=21 | per-agent A0:16 A1:13
t=9000-10800 log_steps=33 {'deposit': 10, 'process': 9, 'gather': 12, 'noop': 2} bin_action_starts=27 | per-agent A0:16 A1:17
t=10800-12600 log_steps=30 {'gather': 12, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=25 | per-agent A0:14 A1:16
t=12600-14400 log_steps=28 {'noop': 3, 'process': 9, 'deposit': 8, 'gather': 8} bin_action_starts=22 | per-agent A0:15 A1:13
t=14400-16200 log_steps=26 {'noop': 3, 'deposit': 8, 'process': 7, 'gather': 8} bin_action_starts=19 | per-agent A0:12 A1:14
t=0-16122 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 5000:1 6000:1 8000:1 10000:1 11000:1 13000:1
t=0-16122 gathers in a zone not serving the critical lane at dispatch: 10/80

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
t=1095 A1 deposit critical=thermal(18%) energy=100
t=1135 A0 process critical=power(18%) energy=100
t=1232 A1 process critical=power(17%) energy=100
t=1281 A0 deposit critical=power(17%) energy=100
t=1333 A1 deposit critical=power(17%) energy=100
t=1397 A0 process critical=power(16%) energy=100
t=1493 A1 process critical=power(16%) energy=100
t=1536 A0 deposit critical=power(16%) energy=100
t=1569 A1 deposit critical=power(15%) energy=100
t=1676 A0 process critical=power(15%) energy=100
t=1689 A1 process critical=power(15%) energy=100
t=1728 A0 deposit critical=power(14%) energy=100
t=1792 A1 deposit critical=power(14%) energy=100
t=2118 A0 gather critical=power(12%) energy=100
t=2171 A1 gather critical=power(12%) energy=100
t=2226 A0 gather critical=power(11%) energy=100
t=2264 A1 gather critical=power(11%) energy=100
t=2343 A0 gather critical=power(11%) energy=99
t=2427 A1 gather critical=power(10%) energy=99
t=2476 A0 gather critical=power(10%) energy=99
t=2513 A1 gather critical=power(10%) energy=99
t=2817 A0 noop critical=power(8%) energy=92
t=2857 A0 process critical=power(7%) energy=98
t=2910 A1 noop critical=power(7%) energy=97
t=2957 A0 deposit critical=power(7%) energy=100
t=3005 A1 process critical=power(10%) energy=100
t=3007 A0 process critical=power(10%) energy=100
t=3097 A1 deposit critical=power(9%) energy=100
t=3150 A0 deposit critical=power(12%) energy=100
t=3177 A1 process critical=power(14%) energy=100
t=3249 A0 process critical=power(14%) energy=100
t=3304 A1 deposit critical=power(14%) energy=100
t=3352 A0 deposit critical=biofilter(14%) energy=100
t=3425 A1 process critical=biofilter(14%) energy=100
t=3527 A0 process critical=biofilter(14%) energy=100
t=3588 A1 deposit critical=biofilter(14%) energy=100
t=3674 A0 deposit critical=biofilter(14%) energy=100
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
t=4824 A0 noop critical=biofilter(12%) energy=90
t=4878 A0 process critical=biofilter(12%) energy=98
t=4949 A1 noop critical=biofilter(11%) energy=92
t=5003 A0 deposit critical=biofilter(11%) energy=100
t=5081 A1 process critical=biofilter(13%) energy=100
t=5127 A0 process critical=biofilter(13%) energy=100
t=5160 A1 deposit critical=biofilter(13%) energy=100
t=5218 A0 deposit critical=thermal(14%) energy=100
t=5229 A1 process critical=thermal(14%) energy=100
t=5252 A0 process critical=thermal(14%) energy=100
t=5276 A1 deposit critical=thermal(14%) energy=100
t=5331 A1 process critical=thermal(14%) energy=100
t=5429 A0 deposit critical=thermal(14%) energy=100
t=5495 A1 deposit critical=thermal(13%) energy=100
t=5570 A0 process critical=thermal(13%) energy=100
t=5624 A1 process critical=thermal(13%) energy=100
t=5679 A0 deposit critical=thermal(13%) energy=100
t=5716 A1 deposit critical=thermal(13%) energy=100
t=5926 A0 gather critical=thermal(12%) energy=100
t=6001 A1 gather critical=thermal(11%) energy=100
t=6086 A0 gather critical=thermal(11%) energy=99
t=6127 A1 gather critical=thermal(11%) energy=99
t=6200 A0 gather critical=thermal(11%) energy=98
t=6295 A1 gather critical=power(10%) energy=98
t=6343 A0 gather critical=power(10%) energy=97
t=6417 A1 gather critical=power(10%) energy=97
t=6693 A0 noop critical=power(8%) energy=96
t=6694 A1 noop critical=power(8%) energy=95
t=6792 A0 process critical=power(7%) energy=100
t=6873 A1 process critical=power(7%) energy=100
t=6913 A0 deposit critical=power(6%) energy=100
t=6939 A1 deposit critical=power(6%) energy=100
t=6987 A0 process critical=power(6%) energy=100
t=7051 A1 process critical=power(6%) energy=100
t=7109 A0 deposit critical=power(5%) energy=100
t=7167 A1 deposit critical=power(5%) energy=100
t=7168 A0 process critical=power(5%) energy=100
t=7189 A1 process critical=power(5%) energy=100
t=7269 A0 deposit critical=power(4%) energy=100
t=7323 A1 deposit critical=power(4%) energy=100
t=7334 A0 process critical=power(4%) energy=100
t=7361 A1 process critical=power(4%) energy=100
t=7374 A0 deposit critical=power(4%) energy=100
t=7473 A1 deposit critical=power(3%) energy=100
t=7591 A0 gather critical=power(2%) energy=100
t=7644 A0 gather critical=power(2%) energy=100
t=7688 A0 gather critical=power(2%) energy=99
t=7792 A1 gather critical=power(1%) energy=100
t=7821 A0 gather critical=power(1%) energy=99
t=7843 A1 gather critical=power(1%) energy=100
t=7971 A1 gather critical=power(0%) energy=99
t=8019 A1 gather critical=power(0%) energy=99
t=8166 A0 noop critical=power(0%) energy=93
t=8188 A0 process critical=power(0%) energy=96
t=8351 A0 deposit critical=power(0%) energy=100
t=8354 A1 noop critical=power(3%) energy=94
t=8375 A0 process critical=power(3%) energy=100
t=8460 A1 process critical=power(2%) energy=100
t=8533 A0 deposit critical=power(2%) energy=100
t=8554 A1 deposit critical=power(5%) energy=100
t=8661 A0 process critical=power(7%) energy=100
t=8700 A1 process critical=power(7%) energy=100
t=8719 A0 deposit critical=power(7%) energy=100
t=8764 A0 process critical=power(9%) energy=100
t=8835 A1 deposit critical=power(9%) energy=100
t=8922 A0 deposit critical=thermal(11%) energy=100
t=8995 A1 process critical=thermal(10%) energy=100
t=9067 A1 deposit critical=thermal(10%) energy=100
t=9079 A1 process critical=thermal(10%) energy=100
t=9125 A1 deposit critical=thermal(10%) energy=100
t=9212 A0 gather critical=thermal(9%) energy=100
t=9229 A0 gather critical=thermal(9%) energy=99
t=9264 A0 gather critical=thermal(9%) energy=98
t=9290 A0 gather critical=thermal(9%) energy=97
t=9327 A1 gather critical=thermal(9%) energy=100
t=9350 A1 gather critical=thermal(9%) energy=99
t=9369 A1 gather critical=thermal(9%) energy=98
t=9431 A1 gather critical=thermal(9%) energy=97
t=9558 A0 noop critical=thermal(8%) energy=98
t=9613 A0 process critical=thermal(8%) energy=100
t=9697 A1 noop critical=thermal(8%) energy=93
t=9740 A0 deposit critical=thermal(7%) energy=100
t=9783 A1 process critical=thermal(9%) energy=100
t=9814 A0 process critical=thermal(9%) energy=100
t=9865 A1 deposit critical=thermal(9%) energy=100
t=9925 A0 deposit critical=thermal(10%) energy=100
t=9977 A1 process critical=thermal(11%) energy=100
t=10019 A0 process critical=thermal(10%) energy=100
t=10081 A1 deposit critical=thermal(10%) energy=100
t=10131 A0 deposit critical=thermal(11%) energy=100
t=10185 A1 process critical=thermal(12%) energy=100
t=10210 A0 process critical=thermal(12%) energy=100
t=10263 A1 deposit critical=thermal(12%) energy=100
t=10287 A0 deposit critical=power(12%) energy=100
t=10314 A1 process critical=power(12%) energy=100
t=10466 A1 deposit critical=power(11%) energy=100
t=10586 A0 gather critical=power(10%) energy=100
t=10630 A0 gather critical=power(10%) energy=100
t=10702 A0 gather critical=power(10%) energy=99
t=10784 A1 gather critical=power(9%) energy=100
t=10862 A0 gather critical=power(9%) energy=99
t=10905 A1 gather critical=power(8%) energy=100
t=10998 A1 gather critical=power(8%) energy=99
t=11039 A1 gather critical=power(7%) energy=99
t=11186 A0 noop critical=power(7%) energy=91
t=11211 A0 process critical=power(6%) energy=94
t=11272 A0 deposit critical=power(6%) energy=100
t=11288 A0 process critical=power(9%) energy=100
t=11327 A1 noop critical=power(9%) energy=95
t=11385 A0 deposit critical=power(8%) energy=100
t=11408 A1 process critical=thermal(10%) energy=100
t=11438 A0 process critical=thermal(10%) energy=100
t=11547 A1 deposit critical=thermal(10%) energy=100
t=11578 A0 deposit critical=thermal(10%) energy=100
t=11609 A1 process critical=thermal(9%) energy=100
t=11643 A0 process critical=thermal(9%) energy=100
t=11692 A1 deposit critical=thermal(9%) energy=100
t=11739 A0 deposit critical=thermal(9%) energy=100
t=11811 A1 process critical=thermal(9%) energy=100
t=11916 A1 deposit critical=thermal(8%) energy=100
t=11955 A1 process critical=thermal(8%) energy=100
t=12009 A1 deposit critical=thermal(8%) energy=100
t=12126 A0 gather critical=thermal(8%) energy=100
t=12194 A0 gather critical=thermal(7%) energy=99
t=12265 A1 gather critical=thermal(7%) energy=100
t=12309 A0 gather critical=thermal(7%) energy=98
t=12409 A1 gather critical=thermal(6%) energy=99
t=12444 A0 gather critical=thermal(6%) energy=97
t=12477 A1 gather critical=thermal(6%) energy=98
t=12590 A1 gather critical=thermal(6%) energy=97
t=12724 A0 noop critical=thermal(5%) energy=92
t=12800 A0 process critical=thermal(5%) energy=100
t=12845 A1 noop critical=thermal(5%) energy=92
t=12887 A0 deposit critical=thermal(5%) energy=100
t=12962 A1 process critical=thermal(6%) energy=100
t=13034 A0 process critical=thermal(6%) energy=100
t=13105 A1 deposit critical=thermal(6%) energy=100
t=13134 A0 deposit critical=thermal(7%) energy=100
t=13189 A1 process critical=thermal(8%) energy=100
t=13246 A0 process critical=thermal(7%) energy=100
t=13250 A1 deposit critical=thermal(7%) energy=100
t=13327 A1 process critical=thermal(8%) energy=100
t=13377 A0 deposit critical=thermal(8%) energy=100
t=13417 A1 deposit critical=thermal(9%) energy=100
t=13521 A0 process critical=thermal(9%) energy=100
t=13573 A1 process critical=thermal(9%) energy=100
t=13603 A0 deposit critical=thermal(9%) energy=100
t=13649 A1 deposit critical=thermal(10%) energy=100
t=13884 A0 gather critical=thermal(10%) energy=100
t=13912 A0 gather critical=power(10%) energy=99
t=13934 A0 gather critical=power(10%) energy=98
t=13982 A1 gather critical=power(9%) energy=100
t=14018 A0 gather critical=power(9%) energy=97
t=14067 A1 gather critical=power(9%) energy=99
t=14122 A1 gather critical=power(9%) energy=98
t=14165 A1 gather critical=power(8%) energy=97
t=14306 A0 noop critical=power(7%) energy=93
t=14359 A0 process critical=power(7%) energy=100
t=14406 A1 noop critical=power(7%) energy=91
t=14422 A0 deposit critical=power(7%) energy=100
t=14488 A1 process critical=power(6%) energy=100
t=14540 A0 process critical=power(6%) energy=100
t=14541 A1 deposit critical=power(6%) energy=100
t=14604 A1 process critical=power(6%) energy=100
t=14675 A0 deposit critical=power(5%) energy=100
t=14703 A1 deposit critical=power(5%) energy=100
t=14792 A0 process critical=power(4%) energy=100
t=14844 A1 process critical=power(4%) energy=100
t=14864 A0 deposit critical=power(4%) energy=100
t=14926 A0 process critical=power(4%) energy=100
t=14965 A1 deposit critical=power(3%) energy=100
t=14980 A0 deposit critical=power(3%) energy=100
t=14981 A1 process critical=power(3%) energy=100
t=15065 A1 deposit critical=power(3%) energy=100
t=15256 A0 gather critical=power(2%) energy=100
t=15347 A1 gather critical=power(1%) energy=100
t=15437 A0 gather critical=power(0%) energy=100
t=15503 A1 gather critical=power(0%) energy=100
t=15542 A0 gather critical=power(0%) energy=99
t=15566 A1 gather critical=power(0%) energy=99
t=15605 A0 gather critical=power(0%) energy=99
t=15694 A1 gather critical=power(0%) energy=99
t=16004 A0 noop critical=power(0%) energy=94
t=16078 A1 noop critical=power(0%) energy=99
