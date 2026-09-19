## H. HEADER
t=0-12506 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k64/s16_a1 controller=heuristic condition=heuristic_L1_k64 config=level1_1x arm=k64 K=64 jitter_cv=0.5 seed=16
t=0-12506 outcome=loss survival=12506/18000 realized_gap=66.14 cv=0.44 dispatches=190 log_steps=165 deposits(bin)=48
t=0-12506 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-12506 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12506 digest_version=1.1 est_tokens=3500 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=9 B=16 (OBS t=2038) I=100.0
t=3600 20% T=21 P=6 B=14 (OBS t=3518) I=96.1
t=5400 30% T=13 P=5 B=16 (OBS t=5516) I=96.1
t=7200 40% T=17 P=1 B=18 (OBS t=7030) I=29.2
t=9000 50% T=9 P=13 B=14 (OBS t=9016) I=29.2
t=10800 60% T=10 P=5 B=11 (OBS t=11054) I=29.2
t=1 thermal first <= 25% (controller critical= readout)
t=1202 power first <= 25% (controller critical= readout)
t=1902 power first <= 10% (controller critical= readout)
t=3081 power first <= 0% (controller critical= readout)
t=4045 biofilter first <= 25% (controller critical= readout)
t=8782 thermal first <= 10% (controller critical= readout)
t=3127 integrity first < 100 (99.90)
t=12506 integrity floor 0.00
t=12506 DEATH killing lane (last critical readout): power (0% at t=12433)

## T. TRIP/CYCLE TABLE
t=21-2076 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 929t in 4 spans (long: t=1038-1304,t=1593-1903)
t=2076-4028 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 866t in 5 spans
t=4028-5738 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 589t in 5 spans (long: t=5469-5719)
t=5738-7574 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 807t in 5 spans
t=7574-9640 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 980t in 5 spans (long: t=8813-9099)
t=9640-11808 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1165t in 5 spans (long: t=10609-10922,t=11153-11462,t=11492-11789)
t=11808-12506 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-12506 A0 SUMMARY cycles=7 gathers/trip={4: 7} zone_lanes={'T': 8, 'P': 16, 'B/T': 4} mean_cycle=1784t idle=5336t (42.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 28, 'noop': 6, 'process': 24, 'deposit': 24}
t=61-2210 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1000t in 5 spans
t=2210-4212 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 874t in 5 spans (long: t=3549-3832)
t=4212-6129 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 673t in 5 spans
t=6129-8145 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 857t in 5 spans
t=8145-10034 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1024t in 5 spans (long: t=9047-9323)
t=10034-11921 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1104t in 5 spans (long: t=11085-11399,t=11429-11684)
t=11921-12506 A1.C7 Z0>Z3 150t | gather x3 Z3(P)x3
t=0-12506 A1 SUMMARY cycles=7 gathers/trip={3: 1, 4: 6} zone_lanes={'T': 8, 'P': 15, 'B/T': 4} mean_cycle=1778t idle=5573t (44.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 27, 'noop': 6, 'process': 24, 'deposit': 24}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=3081 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 route>Z0 move
t=3127-3165 E.3 integrity 100.0->96.1 (declining)
t=6167-6835 E.4 integrity 96.1->29.2 (declining)
t=12214-12506 E.5 integrity 29.2->0.0 (declining, until end)
t=12506 E.6 end of metrics log outcome=loss
t=11233-12506 TERMINAL SEGMENT (last 15 logged steps):
t=11233 A1 deposit critical=power(4%) energy=100
t=11275 A0 deposit critical=power(6%) energy=100
t=11398 A1 process critical=power(5%) energy=100
t=11461 A0 process critical=power(4%) energy=100
t=11543 A1 deposit critical=power(3%) energy=100
t=11602 A0 deposit critical=power(4%) energy=100
t=11683 A1 process critical=power(3%) energy=100
t=11853 A1 deposit critical=power(2%) energy=100
t=11987 A0 gather critical=power(2%) energy=100
t=12044 A0 gather critical=power(1%) energy=100
t=12118 A1 gather critical=power(1%) energy=100
t=12215 A0 gather critical=power(0%) energy=99
t=12285 A1 gather critical=power(0%) energy=100
t=12362 A0 gather critical=power(0%) energy=99
t=12433 A1 gather critical=power(0%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=23 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 6, 'deposit': 5} bin_action_starts=18 | per-agent A0:12 A1:11
t=1800-3600 log_steps=23 {'process': 7, 'deposit': 6, 'gather': 8, 'noop': 2} bin_action_starts=19 | per-agent A0:12 A1:11
t=3600-5400 log_steps=25 {'deposit': 8, 'process': 7, 'gather': 8, 'noop': 2} bin_action_starts=19 | per-agent A0:14 A1:11
t=5400-7200 log_steps=25 {'process': 7, 'deposit': 8, 'gather': 8, 'noop': 2} bin_action_starts=19 | per-agent A0:13 A1:12
t=7200-9000 log_steps=24 {'process': 7, 'deposit': 7, 'gather': 8, 'noop': 2} bin_action_starts=19 | per-agent A0:11 A1:13
t=9000-10800 log_steps=24 {'process': 7, 'deposit': 7, 'gather': 8, 'noop': 2} bin_action_starts=19 | per-agent A0:11 A1:13
t=10800-12600 log_steps=21 {'process': 7, 'deposit': 7, 'gather': 7} bin_action_starts=17 | per-agent A0:10 A1:11
t=0-12506 critical-lane priority flips per 1000 ticks: 1000:1 4000:2 8000:3 9000:1
t=0-12506 gathers in a zone not serving the critical lane at dispatch: 8/55

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=41 A1 move_to critical=thermal(20%) energy=100
t=167 A0 gather critical=thermal(19%) energy=100
t=248 A1 gather critical=thermal(19%) energy=100
t=273 A0 gather critical=thermal(19%) energy=99
t=362 A1 gather critical=thermal(19%) energy=99
t=423 A0 gather critical=thermal(18%) energy=98
t=532 A1 gather critical=thermal(18%) energy=98
t=623 A0 gather critical=thermal(18%) energy=97
t=689 A1 gather critical=thermal(17%) energy=97
t=1006 A0 noop critical=thermal(16%) energy=100
t=1007 A0 process critical=thermal(16%) energy=100
t=1070 A1 noop critical=thermal(16%) energy=98
t=1202 A0 deposit critical=power(15%) energy=100
t=1283 A1 process critical=power(15%) energy=100
t=1303 A0 process critical=power(15%) energy=100
t=1402 A1 deposit critical=power(14%) energy=100
t=1472 A0 deposit critical=power(13%) energy=100
t=1517 A1 process critical=power(13%) energy=100
t=1562 A0 process critical=power(13%) energy=100
t=1630 A1 deposit critical=power(12%) energy=100
t=1721 A0 deposit critical=power(11%) energy=100
t=1782 A1 process critical=power(11%) energy=100
t=1902 A0 process critical=power(10%) energy=100
t=1947 A1 deposit critical=power(9%) energy=100
t=2038 A0 deposit critical=power(9%) energy=100
t=2053 A1 process critical=power(9%) energy=100
t=2117 A1 deposit critical=power(8%) energy=100
t=2314 A0 gather critical=power(6%) energy=100
t=2368 A0 gather critical=power(6%) energy=100
t=2442 A1 gather critical=power(5%) energy=100
t=2468 A0 gather critical=power(5%) energy=99
t=2534 A1 gather critical=power(5%) energy=100
t=2616 A0 gather critical=power(4%) energy=99
t=2668 A1 gather critical=power(4%) energy=99
t=2875 A1 gather critical=power(2%) energy=99
t=3022 A0 noop critical=power(1%) energy=95
t=3081 A0 process critical=power(0%) energy=100
t=3165 A0 deposit critical=power(0%) energy=100
t=3198 A1 noop critical=power(3%) energy=92
t=3294 A0 process critical=power(2%) energy=100
t=3340 A1 process critical=power(2%) energy=100
t=3414 A0 deposit critical=power(1%) energy=100
t=3444 A1 deposit critical=power(4%) energy=100
t=3479 A0 process critical=power(6%) energy=100
t=3518 A1 process critical=power(6%) energy=100
t=3600 A0 deposit critical=power(6%) energy=100
t=3667 A1 deposit critical=power(8%) energy=100
t=3735 A0 process critical=power(10%) energy=100
t=3831 A1 process critical=power(10%) energy=100
t=3868 A0 deposit critical=power(9%) energy=100
t=3961 A1 deposit critical=power(12%) energy=100
t=4045 A1 process critical=biofilter(13%) energy=100
t=4093 A1 deposit critical=biofilter(13%) energy=100
t=4309 A0 gather critical=biofilter(13%) energy=100
t=4357 A0 gather critical=biofilter(12%) energy=99
t=4388 A0 gather critical=biofilter(12%) energy=99
t=4469 A0 gather critical=biofilter(12%) energy=98
t=4548 A1 gather critical=biofilter(12%) energy=100
t=4699 A1 gather critical=power(12%) energy=99
t=4808 A1 gather critical=power(11%) energy=99
t=4875 A1 gather critical=power(10%) energy=98
t=5009 A0 noop critical=power(9%) energy=95
t=5044 A0 process critical=power(9%) energy=100
t=5111 A0 deposit critical=power(8%) energy=100
t=5157 A0 process critical=power(8%) energy=100
t=5205 A0 deposit critical=power(8%) energy=100
t=5250 A0 process critical=power(7%) energy=100
t=5316 A1 noop critical=power(7%) energy=92
t=5384 A0 deposit critical=power(6%) energy=100
t=5385 A1 process critical=power(6%) energy=100
t=5438 A0 process critical=power(6%) energy=100
t=5516 A1 deposit critical=power(5%) energy=100
t=5591 A0 deposit critical=power(5%) energy=100
t=5648 A1 process critical=power(4%) energy=100
t=5731 A1 deposit critical=power(3%) energy=100
t=5806 A1 process critical=power(3%) energy=100
t=5861 A1 deposit critical=power(2%) energy=100
t=5927 A1 process critical=power(2%) energy=100
t=6012 A0 gather critical=power(1%) energy=100
t=6080 A1 deposit critical=power(1%) energy=100
t=6108 A0 gather critical=power(0%) energy=100
t=6158 A0 gather critical=power(0%) energy=99
t=6222 A0 gather critical=power(0%) energy=99
t=6389 A1 gather critical=power(0%) energy=100
t=6465 A1 gather critical=power(0%) energy=100
t=6539 A0 noop critical=power(0%) energy=93
t=6547 A1 gather critical=power(0%) energy=99
t=6636 A0 process critical=power(0%) energy=100
t=6705 A1 gather critical=power(0%) energy=99
t=6835 A0 deposit critical=power(0%) energy=100
t=6963 A0 process critical=power(2%) energy=100
t=7030 A0 deposit critical=power(1%) energy=100
t=7114 A0 process critical=power(4%) energy=100
t=7148 A1 noop critical=power(3%) energy=90
t=7160 A0 deposit critical=power(3%) energy=100
t=7238 A1 process critical=power(6%) energy=100
t=7285 A0 process critical=power(5%) energy=100
t=7343 A1 deposit critical=power(5%) energy=100
t=7410 A0 deposit critical=power(7%) energy=100
t=7465 A1 process critical=power(10%) energy=100
t=7627 A1 deposit critical=power(9%) energy=100
t=7700 A1 process critical=power(11%) energy=100
t=7791 A0 gather critical=power(10%) energy=100
t=7854 A1 deposit critical=power(10%) energy=100
t=7878 A0 gather critical=power(13%) energy=100
t=7942 A1 process critical=power(12%) energy=100
t=7964 A0 gather critical=power(12%) energy=99
t=8035 A1 deposit critical=power(11%) energy=100
t=8062 A0 gather critical=thermal(13%) energy=99
t=8315 A1 gather critical=thermal(12%) energy=100
t=8354 A1 gather critical=thermal(12%) energy=99
t=8373 A1 gather critical=thermal(12%) energy=98
t=8423 A1 gather critical=power(11%) energy=97
t=8520 A0 noop critical=power(11%) energy=100
t=8618 A0 process critical=power(10%) energy=100
t=8709 A0 deposit critical=power(9%) energy=100
t=8782 A0 process critical=thermal(10%) energy=100
t=8870 A1 noop critical=thermal(10%) energy=100
t=8978 A0 deposit critical=thermal(9%) energy=100
t=9016 A1 process critical=thermal(9%) energy=100
t=9098 A0 process critical=thermal(9%) energy=100
t=9168 A1 deposit critical=thermal(9%) energy=100
t=9267 A0 deposit critical=thermal(10%) energy=100
t=9322 A1 process critical=thermal(10%) energy=100
t=9342 A0 process critical=thermal(10%) energy=100
t=9412 A1 deposit critical=thermal(10%) energy=100
t=9508 A0 deposit critical=thermal(11%) energy=100
t=9564 A1 process critical=thermal(11%) energy=100
t=9690 A1 deposit critical=thermal(11%) energy=100
t=9750 A1 process critical=thermal(11%) energy=100
t=9801 A0 gather critical=thermal(11%) energy=100
t=9852 A1 deposit critical=thermal(11%) energy=100
t=9963 A0 gather critical=power(11%) energy=99
t=10084 A0 gather critical=power(10%) energy=98
t=10185 A0 gather critical=power(9%) energy=97
t=10284 A1 gather critical=power(8%) energy=100
t=10336 A1 gather critical=power(8%) energy=100
t=10361 A1 gather critical=power(8%) energy=99
t=10422 A1 gather critical=power(7%) energy=99
t=10503 A0 noop critical=power(7%) energy=92
t=10578 A0 process critical=power(6%) energy=100
t=10677 A1 noop critical=power(5%) energy=91
t=10782 A0 deposit critical=power(4%) energy=100
t=10816 A1 process critical=power(4%) energy=100
t=10921 A0 process critical=power(3%) energy=100
t=10984 A1 deposit critical=power(3%) energy=100
t=10985 A0 deposit critical=power(6%) energy=100
t=11054 A1 process critical=power(5%) energy=100
t=11122 A0 process critical=power(5%) energy=100
t=11233 A1 deposit critical=power(4%) energy=100
t=11275 A0 deposit critical=power(6%) energy=100
t=11398 A1 process critical=power(5%) energy=100
t=11461 A0 process critical=power(4%) energy=100
t=11543 A1 deposit critical=power(3%) energy=100
t=11602 A0 deposit critical=power(4%) energy=100
t=11683 A1 process critical=power(3%) energy=100
t=11853 A1 deposit critical=power(2%) energy=100
t=11987 A0 gather critical=power(2%) energy=100
t=12044 A0 gather critical=power(1%) energy=100
t=12118 A1 gather critical=power(1%) energy=100
t=12215 A0 gather critical=power(0%) energy=99
t=12285 A1 gather critical=power(0%) energy=100
t=12362 A0 gather critical=power(0%) energy=99
t=12433 A1 gather critical=power(0%) energy=99
