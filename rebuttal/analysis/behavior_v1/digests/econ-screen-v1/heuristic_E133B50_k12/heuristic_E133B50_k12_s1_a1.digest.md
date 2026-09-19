## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k12/s1_a1 controller=heuristic condition=heuristic_E133B50_k12 config=econ_m133_b50_1x arm=k12 K=12 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=28.13 cv=1.49 dispatches=638 log_steps=547 deposits(bin)=164
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9089 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=8 B=15 (OBS t=2014) I=100.0
t=3600 20% T=40 P=20 B=22 (OBS t=3505) I=100.0
t=5400 30% T=30 P=28 B=39 (OBS t=5502) I=100.0
t=7200 40% T=33 P=29 B=36 (OBS t=7000) I=100.0
t=9000 50% T=31 P=29 B=31 (OBS t=9008) I=100.0
t=10800 60% T=25 P=25 B=27 (OBS t=11005) I=100.0
t=12600 70% T=25 P=21 B=23 (OBS t=12501) I=100.0
t=14400 80% T=28 P=16 B=35 (OBS t=14500) I=100.0
t=16200 90% T=20 P=22 B=31 (OBS t=16000) I=100.0
t=18000 100% T=23 P=15 B=27 (OBS t=18005) I=100.0
t=1494 power first <= 25% (controller critical= readout)
t=3270 biofilter first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-773 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 136t in 4 spans
t=773-1776 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 130t in 4 spans
t=1776-2570 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 63t in 2 spans
t=2570-3575 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 145t in 4 spans
t=3575-4370 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 111t in 3 spans
t=4370-5352 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 105t in 3 spans
t=5352-6109 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 67t in 2 spans
t=6109-6770 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6770-7540 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 62t in 2 spans
t=7540-8216 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 55t in 2 spans
t=8216-8976 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 57t in 2 spans
t=8976-9483 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9483-10264 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 102t in 3 spans
t=10264-11658 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 122t in 3 spans
t=11658-12349 A0.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 27t in 1 spans
t=12349-13133 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13133-14108 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 84t in 3 spans
t=14108-14831 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 28t in 1 spans
t=14831-15463 A0.C19 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 31t in 1 spans
t=15463-16261 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 86t in 2 spans
t=16261-16978 A0.C21 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 76t in 2 spans
t=16978-17597 A0.C22 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 73t in 2 spans
t=17597-18001 A0.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-18000 A0 SUMMARY cycles=23 gathers/trip={1: 1, 2: 1, 3: 1, 4: 20} zone_lanes={'T': 20, 'B/T': 16, 'P': 50} mean_cycle=782t idle=1560t (8.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 86, 'noop': 23, 'process': 82, 'deposit': 82}
t=41-808 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 95t in 3 spans
t=808-1804 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 100t in 3 spans
t=1804-2609 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 137t in 4 spans
t=2609-3605 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 104t in 3 spans
t=3605-4404 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 88t in 3 spans
t=4404-5374 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 88t in 3 spans
t=5374-6144 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 60t in 2 spans
t=6144-6792 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 28t in 1 spans
t=6792-7412 A1.C9 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 74t in 2 spans
t=7412-8116 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 27t in 1 spans
t=8116-8840 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 103t in 3 spans
t=8840-9509 A1.C12 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 73t in 2 spans
t=9509-10247 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 94t in 3 spans
t=10247-11033 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 80t in 2 spans
t=11033-11748 A1.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 73t in 2 spans
t=11748-12719 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 54t in 2 spans
t=12719-13459 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 59t in 2 spans
t=13459-14393 A1.C18 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 64t in 2 spans
t=14393-15703 A1.C19 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 32t in 1 spans
t=15703-16416 A1.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 122t in 4 spans
t=16416-17108 A1.C21 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 28t in 1 spans
t=17108-17639 A1.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 30t in 1 spans
t=17639-18001 A1.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-18000 A1 SUMMARY cycles=23 gathers/trip={1: 1, 2: 1, 3: 1, 4: 20} zone_lanes={'T': 28, 'B/T': 20, 'P': 38} mean_cycle=781t idle=1613t (9.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 86, 'noop': 22, 'process': 82, 'deposit': 82}

## E. EVENT LOG
t=0 E.1 warn: 11 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18001 E.2 end of metrics log outcome=win
t=17559-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17559 A1 process critical=power(36%) energy=94
t=17594 A1 deposit critical=power(35%) energy=98
t=17768 A0 gather critical=power(35%) energy=100
t=17807 A0 gather critical=power(34%) energy=100
t=17821 A1 gather critical=power(34%) energy=100
t=17835 A0 gather critical=power(34%) energy=99
t=17844 A1 gather critical=power(33%) energy=100
t=17863 A0 gather critical=power(33%) energy=99
t=17884 A1 gather critical=power(33%) energy=99
t=17902 A1 gather critical=power(32%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=58 {'gather': 22, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=48 | per-agent A0:30 A1:28
t=7200-9000 log_steps=66 {'noop': 6, 'process': 22, 'deposit': 22, 'gather': 16} bin_action_starts=48 | per-agent A0:35 A1:31
t=9000-10800 log_steps=51 {'gather': 20, 'noop': 6, 'process': 13, 'deposit': 12} bin_action_starts=44 | per-agent A0:22 A1:29
t=10800-12600 log_steps=54 {'deposit': 18, 'process': 18, 'gather': 14, 'noop': 4} bin_action_starts=39 | per-agent A0:24 A1:30
t=12600-14400 log_steps=57 {'gather': 18, 'deposit': 18, 'process': 17, 'noop': 4} bin_action_starts=45 | per-agent A0:28 A1:29
t=14400-16200 log_steps=50 {'noop': 5, 'process': 16, 'deposit': 14, 'gather': 15} bin_action_starts=38 | per-agent A0:31 A1:19
t=16200-18000 log_steps=53 {'deposit': 16, 'process': 14, 'gather': 19, 'noop': 4} bin_action_starts=45 | per-agent A0:25 A1:28
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 5000:2 6000:1 7000:1 8000:1 9000:2 11000:5 12000:2 13000:4 15000:1 16000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 31/172

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=21 A1 move_to critical=thermal(40%) energy=100
t=162 A0 gather critical=thermal(38%) energy=100
t=191 A0 gather critical=thermal(38%) energy=99
t=217 A1 gather critical=thermal(38%) energy=100
t=230 A0 gather critical=thermal(38%) energy=98
t=241 A1 gather critical=thermal(38%) energy=99
t=260 A0 gather critical=thermal(37%) energy=97
t=273 A1 gather critical=thermal(37%) energy=98
t=300 A1 gather critical=thermal(37%) energy=97
t=487 A0 noop critical=thermal(35%) energy=91
t=497 A0 process critical=thermal(35%) energy=92
t=530 A1 noop critical=thermal(35%) energy=91
t=541 A0 deposit critical=thermal(35%) energy=98
t=557 A1 process critical=biofilter(37%) energy=95
t=573 A0 process critical=biofilter(37%) energy=100
t=604 A1 deposit critical=biofilter(37%) energy=100
t=614 A0 deposit critical=biofilter(37%) energy=100
t=630 A1 process critical=biofilter(37%) energy=100
t=634 A0 process critical=biofilter(37%) energy=100
t=663 A1 deposit critical=biofilter(37%) energy=100
t=684 A1 process critical=biofilter(37%) energy=100
t=688 A0 deposit critical=biofilter(37%) energy=100
t=692 A0 process critical=biofilter(37%) energy=100
t=720 A1 deposit critical=biofilter(37%) energy=100
t=733 A1 process critical=biofilter(37%) energy=100
t=747 A0 deposit critical=biofilter(37%) energy=100
t=769 A1 deposit critical=biofilter(36%) energy=100
t=1023 A0 gather critical=power(33%) energy=100
t=1040 A0 gather critical=power(33%) energy=99
t=1060 A1 gather critical=power(33%) energy=100
t=1080 A0 gather critical=power(32%) energy=99
t=1093 A1 gather critical=power(32%) energy=99
t=1105 A0 gather critical=power(32%) energy=98
t=1119 A1 gather critical=power(32%) energy=99
t=1145 A1 gather critical=power(31%) energy=98
t=1494 A0 noop critical=power(25%) energy=91
t=1506 A0 process critical=power(25%) energy=92
t=1531 A1 noop critical=power(25%) energy=92
t=1548 A1 process critical=power(25%) energy=95
t=1559 A0 deposit critical=power(24%) energy=100
t=1573 A0 process critical=power(24%) energy=100
t=1589 A1 deposit critical=power(24%) energy=100
t=1607 A1 process critical=power(24%) energy=100
t=1621 A0 deposit critical=power(23%) energy=100
t=1637 A0 process critical=power(23%) energy=100
t=1647 A1 deposit critical=power(23%) energy=100
t=1653 A1 process critical=power(23%) energy=100
t=1680 A0 deposit critical=power(22%) energy=100
t=1698 A0 process critical=power(22%) energy=100
t=1711 A1 deposit critical=power(22%) energy=100
t=1720 A1 process critical=power(22%) energy=100
t=1734 A0 deposit critical=power(22%) energy=100
t=1776 A1 deposit critical=power(21%) energy=100
t=1961 A0 gather critical=power(18%) energy=100
t=1975 A1 gather critical=power(18%) energy=100
t=1980 A0 gather critical=power(18%) energy=100
t=1993 A1 gather critical=power(17%) energy=100
t=2014 A0 gather critical=power(17%) energy=99
t=2020 A1 gather critical=power(17%) energy=99
t=2037 A0 gather critical=power(17%) energy=99
t=2045 A1 gather critical=power(16%) energy=99
t=2298 A0 noop critical=power(12%) energy=91
t=2321 A1 noop critical=power(12%) energy=92
t=2322 A0 process critical=power(12%) energy=95
t=2332 A1 process critical=power(12%) energy=94
t=2361 A0 deposit critical=power(11%) energy=100
t=2375 A0 process critical=power(17%) energy=100
t=2396 A1 deposit critical=power(17%) energy=100
t=2404 A1 process critical=power(23%) energy=100
t=2418 A0 deposit critical=power(22%) energy=100
t=2437 A0 process critical=power(28%) energy=100
t=2454 A1 deposit critical=power(28%) energy=100
t=2464 A1 process critical=biofilter(29%) energy=100
t=2483 A0 deposit critical=biofilter(29%) energy=100
t=2489 A0 process critical=biofilter(29%) energy=100
t=2512 A1 deposit critical=biofilter(28%) energy=100
t=2525 A1 process critical=biofilter(28%) energy=100
t=2536 A0 deposit critical=biofilter(28%) energy=100
t=2567 A1 deposit critical=biofilter(28%) energy=100
t=2823 A0 gather critical=biofilter(27%) energy=100
t=2839 A0 gather critical=biofilter(27%) energy=99
t=2855 A0 gather critical=biofilter(27%) energy=99
t=2872 A1 gather critical=biofilter(27%) energy=100
t=2878 A0 gather critical=biofilter(27%) energy=98
t=2902 A1 gather critical=biofilter(27%) energy=99
t=2927 A1 gather critical=biofilter(27%) energy=99
t=2945 A1 gather critical=biofilter(26%) energy=98
t=3270 A0 noop critical=biofilter(25%) energy=92
t=3290 A0 process critical=biofilter(25%) energy=95
t=3319 A1 noop critical=biofilter(25%) energy=90
t=3337 A1 process critical=biofilter(25%) energy=93
t=3349 A0 deposit critical=biofilter(25%) energy=100
t=3364 A0 process critical=biofilter(29%) energy=100
t=3378 A1 deposit critical=biofilter(28%) energy=98
t=3391 A1 process critical=biofilter(32%) energy=100
t=3413 A0 deposit critical=biofilter(32%) energy=100
t=3436 A0 process critical=biofilter(36%) energy=100
t=3456 A1 deposit critical=biofilter(36%) energy=100
t=3457 A1 process critical=biofilter(40%) energy=100
t=3480 A0 deposit critical=biofilter(40%) energy=100
t=3496 A0 process critical=power(41%) energy=100
t=3505 A1 deposit critical=power(41%) energy=100
t=3517 A1 process critical=power(40%) energy=100
t=3536 A0 deposit critical=power(40%) energy=100
t=3572 A1 deposit critical=power(39%) energy=100
t=3755 A0 gather critical=power(36%) energy=100
t=3774 A0 gather critical=power(36%) energy=100
t=3785 A1 gather critical=power(36%) energy=100
t=3794 A0 gather critical=power(36%) energy=99
t=3810 A1 gather critical=power(36%) energy=100
t=3829 A0 gather critical=power(35%) energy=99
t=3839 A1 gather critical=power(35%) energy=99
t=3871 A1 gather critical=power(35%) energy=99
t=4088 A0 noop critical=power(31%) energy=91
t=4101 A0 process critical=power(31%) energy=93
t=4137 A1 noop critical=power(30%) energy=91
t=4148 A0 deposit critical=power(30%) energy=100
t=4168 A1 process critical=power(36%) energy=96
t=4184 A0 process critical=power(35%) energy=100
t=4215 A1 deposit critical=power(35%) energy=100
t=4216 A0 deposit critical=power(41%) energy=100
t=4229 A1 process critical=power(47%) energy=100
t=4245 A0 process critical=power(46%) energy=100
t=4263 A1 deposit critical=power(46%) energy=100
t=4276 A1 process critical=power(52%) energy=100
t=4286 A0 deposit critical=power(52%) energy=100
t=4302 A0 process critical=biofilter(52%) energy=100
t=4313 A1 deposit critical=biofilter(52%) energy=100
t=4328 A1 process critical=biofilter(52%) energy=100
t=4343 A0 deposit critical=biofilter(52%) energy=100
t=4368 A1 deposit critical=biofilter(52%) energy=100
t=4632 A0 gather critical=biofilter(51%) energy=100
t=4657 A0 gather critical=biofilter(51%) energy=99
t=4673 A1 gather critical=biofilter(51%) energy=100
t=4680 A0 gather critical=biofilter(50%) energy=99
t=4703 A1 gather critical=biofilter(50%) energy=99
t=4715 A0 gather critical=biofilter(50%) energy=98
t=4728 A1 gather critical=biofilter(50%) energy=99
t=4753 A1 gather critical=biofilter(50%) energy=98
t=5091 A0 noop critical=biofilter(49%) energy=91
t=5092 A0 process critical=biofilter(49%) energy=91
t=5121 A1 noop critical=biofilter(48%) energy=90
t=5142 A1 process critical=biofilter(48%) energy=93
t=5158 A0 deposit critical=biofilter(48%) energy=100
t=5167 A0 process critical=biofilter(52%) energy=100
t=5175 A1 deposit critical=biofilter(52%) energy=97
t=5176 A1 process critical=biofilter(56%) energy=98
t=5201 A0 deposit critical=biofilter(56%) energy=100
t=5212 A0 process critical=biofilter(60%) energy=100
t=5216 A1 deposit critical=biofilter(60%) energy=100
t=5236 A1 process critical=power(60%) energy=100
t=5258 A0 deposit critical=power(60%) energy=100
t=5268 A0 process critical=power(60%) energy=100
t=5282 A1 deposit critical=power(59%) energy=100
t=5298 A1 process critical=power(59%) energy=100
t=5312 A0 deposit critical=power(59%) energy=100
t=5344 A1 deposit critical=power(58%) energy=100
t=5527 A0 gather critical=power(55%) energy=100
t=5553 A0 gather critical=power(55%) energy=100
t=5567 A1 gather critical=power(55%) energy=100
t=5575 A0 gather critical=power(55%) energy=99
t=5597 A1 gather critical=power(54%) energy=100
t=5615 A0 gather critical=power(54%) energy=99
t=5626 A1 gather critical=power(54%) energy=99
t=5646 A1 gather critical=power(53%) energy=99
t=5865 A0 noop critical=power(50%) energy=90
t=5877 A0 process critical=power(50%) energy=92
t=5903 A1 noop critical=power(49%) energy=90
t=5911 A1 process critical=power(49%) energy=91
t=5921 A0 deposit critical=power(49%) energy=98
t=5940 A0 process critical=power(55%) energy=100
t=5951 A1 deposit critical=power(54%) energy=97
t=5971 A1 process critical=thermal(56%) energy=100
t=5983 A0 deposit critical=thermal(56%) energy=100
t=6004 A0 process critical=thermal(56%) energy=100
t=6019 A1 deposit critical=thermal(56%) energy=100
t=6020 A1 process critical=thermal(56%) energy=100
t=6039 A0 deposit critical=thermal(56%) energy=100
t=6050 A0 process critical=thermal(55%) energy=100
t=6051 A1 deposit critical=thermal(55%) energy=100
t=6064 A1 process critical=thermal(55%) energy=100
t=6081 A0 deposit critical=thermal(55%) energy=100
t=6104 A1 deposit critical=thermal(55%) energy=100
t=6255 A0 gather critical=thermal(53%) energy=100
t=6273 A0 gather critical=thermal(53%) energy=99
t=6285 A1 gather critical=thermal(53%) energy=100
t=6297 A0 gather critical=thermal(53%) energy=98
t=6303 A1 gather critical=thermal(53%) energy=99
t=6317 A0 gather critical=thermal(53%) energy=97
t=6327 A1 gather critical=thermal(53%) energy=98
t=6359 A1 gather critical=thermal(52%) energy=97
t=6548 A0 noop critical=thermal(51%) energy=91
t=6555 A0 process critical=thermal(50%) energy=92
t=6574 A1 noop critical=thermal(50%) energy=91
t=6586 A1 process critical=thermal(50%) energy=92
t=6593 A0 deposit critical=thermal(50%) energy=98
t=6609 A0 process critical=thermal(54%) energy=100
t=6630 A1 deposit critical=thermal(54%) energy=98
t=6634 A1 process critical=thermal(56%) energy=99
t=6641 A0 deposit critical=thermal(56%) energy=100
t=6661 A0 process critical=thermal(59%) energy=100
t=6667 A1 deposit critical=thermal(59%) energy=100
t=6669 A1 process critical=thermal(61%) energy=100
t=6692 A0 deposit critical=thermal(61%) energy=100
t=6700 A0 process critical=power(62%) energy=100
t=6708 A1 deposit critical=power(62%) energy=100
t=6714 A1 process critical=power(62%) energy=100
t=6742 A0 deposit critical=power(61%) energy=100
t=6768 A1 deposit critical=power(61%) energy=100
t=6946 A0 gather critical=power(58%) energy=100
t=6968 A1 gather critical=power(58%) energy=100
t=6974 A0 gather critical=power(58%) energy=100
t=6987 A1 gather critical=power(57%) energy=100
t=7000 A0 gather critical=power(57%) energy=99
t=7032 A0 gather critical=power(57%) energy=99
t=7237 A1 noop critical=power(53%) energy=90
t=7258 A1 process critical=power(53%) energy=93
t=7297 A0 noop critical=power(52%) energy=91
t=7324 A1 deposit critical=power(52%) energy=100
t=7333 A0 process critical=power(54%) energy=97
t=7334 A1 process critical=power(54%) energy=100
t=7373 A0 deposit critical=power(53%) energy=100
t=7381 A1 deposit critical=power(59%) energy=100
t=7389 A0 process critical=power(61%) energy=100
t=7421 A0 deposit critical=power(60%) energy=100
t=7429 A0 process critical=thermal(62%) energy=100
t=7465 A0 deposit critical=thermal(61%) energy=100
t=7476 A0 process critical=thermal(61%) energy=100
t=7511 A0 deposit critical=thermal(61%) energy=100
t=7583 A1 gather critical=thermal(60%) energy=100
t=7603 A1 gather critical=thermal(60%) energy=100
t=7638 A1 gather critical=thermal(60%) energy=99
t=7656 A1 gather critical=thermal(59%) energy=99
t=7689 A0 gather critical=thermal(59%) energy=100
t=7710 A0 gather critical=thermal(59%) energy=99
t=7737 A0 gather critical=thermal(59%) energy=98
t=7756 A0 gather critical=thermal(58%) energy=97
t=7907 A1 noop critical=thermal(57%) energy=91
t=7913 A1 process critical=thermal(57%) energy=92
t=7955 A1 deposit critical=thermal(56%) energy=98
t=7970 A1 process critical=thermal(56%) energy=100
t=7976 A0 noop critical=thermal(56%) energy=91
t=7984 A0 process critical=thermal(56%) energy=92
t=8005 A1 deposit critical=thermal(56%) energy=100
t=8012 A1 process critical=thermal(56%) energy=100
t=8018 A0 deposit critical=thermal(56%) energy=96
t=8032 A0 process critical=thermal(58%) energy=98
t=8044 A1 deposit critical=thermal(58%) energy=100
t=8059 A1 process critical=thermal(57%) energy=100
t=8070 A0 deposit critical=thermal(57%) energy=100
t=8087 A0 process critical=thermal(59%) energy=100
t=8094 A1 deposit critical=thermal(59%) energy=100
t=8127 A0 deposit critical=thermal(59%) energy=100
t=8136 A0 process critical=thermal(61%) energy=100
t=8177 A0 deposit critical=thermal(60%) energy=100
t=8261 A1 gather critical=power(61%) energy=100
t=8280 A1 gather critical=power(60%) energy=99
t=8307 A1 gather critical=power(60%) energy=98
t=8331 A1 gather critical=power(59%) energy=97
t=8390 A0 gather critical=power(58%) energy=100
t=8412 A0 gather critical=power(58%) energy=100
t=8430 A0 gather critical=power(58%) energy=99
t=8464 A0 gather critical=power(57%) energy=99
t=8557 A1 noop critical=power(56%) energy=91
t=8573 A1 process critical=power(55%) energy=93
t=8617 A1 deposit critical=power(55%) energy=99
t=8627 A1 process critical=power(55%) energy=100
t=8681 A1 deposit critical=power(54%) energy=100
t=8701 A1 process critical=power(53%) energy=100
t=8724 A0 noop critical=power(53%) energy=93
t=8743 A0 process critical=power(53%) energy=96
t=8746 A1 deposit critical=power(53%) energy=100
t=8760 A1 process critical=power(52%) energy=100
t=8788 A0 deposit critical=power(52%) energy=100
t=8794 A0 process critical=power(56%) energy=100
t=8795 A1 deposit critical=power(56%) energy=100
t=8839 A0 deposit critical=power(55%) energy=100
t=8853 A0 process critical=power(57%) energy=100
t=8898 A0 deposit critical=power(56%) energy=100
t=8911 A0 process critical=power(58%) energy=100
t=8943 A0 deposit critical=power(57%) energy=100
t=9015 A1 gather critical=power(58%) energy=100
t=9034 A1 gather critical=power(58%) energy=100
t=9054 A1 gather critical=power(58%) energy=99
t=9157 A0 gather critical=power(56%) energy=100
t=9295 A1 noop critical=power(54%) energy=90
t=9310 A1 process critical=power(53%) energy=93
t=9348 A1 deposit critical=power(53%) energy=98
t=9356 A1 process critical=power(55%) energy=99
t=9397 A0 noop critical=power(54%) energy=91
t=9412 A1 deposit critical=power(54%) energy=100
t=9421 A0 process critical=power(55%) energy=94
t=9429 A1 process critical=power(55%) energy=100
t=9456 A0 deposit critical=power(55%) energy=99
t=9484 A1 deposit critical=power(56%) energy=100
t=9658 A0 gather critical=thermal(55%) energy=100
t=9663 A1 gather critical=thermal(55%) energy=100
t=9680 A0 gather critical=thermal(55%) energy=100
t=9681 A1 gather critical=thermal(55%) energy=99
t=9703 A0 gather critical=power(55%) energy=99
t=9710 A1 gather critical=power(55%) energy=98
t=9727 A0 gather critical=power(54%) energy=99
t=9744 A1 gather critical=power(54%) energy=97
t=9969 A1 noop critical=power(51%) energy=92
t=9982 A0 noop critical=power(50%) energy=92
t=9989 A1 process critical=power(50%) energy=95
t=10000 A0 process critical=power(50%) energy=94
t=10031 A1 deposit critical=power(49%) energy=100
t=10038 A0 deposit critical=power(49%) energy=100
t=10045 A1 process critical=power(51%) energy=100
t=10059 A0 process critical=power(51%) energy=100
t=10089 A1 deposit critical=power(51%) energy=100
t=10094 A0 deposit critical=power(50%) energy=100
t=10112 A1 process critical=power(52%) energy=100
t=10135 A0 process critical=power(52%) energy=100
t=10153 A1 deposit critical=power(51%) energy=100
t=10166 A1 process critical=power(51%) energy=100
t=10183 A0 deposit critical=power(51%) energy=100
t=10187 A0 process critical=power(53%) energy=100
t=10220 A1 deposit critical=power(52%) energy=100
t=10222 A0 deposit critical=power(52%) energy=100
t=10428 A1 gather critical=power(51%) energy=100
t=10444 A0 noop critical=power(51%) energy=100
t=10455 A1 gather critical=power(51%) energy=100
t=10478 A1 gather critical=power(50%) energy=99
t=10509 A1 gather critical=power(50%) energy=99
t=10667 A0 gather critical=power(47%) energy=87
t=10690 A0 gather critical=power(47%) energy=87
t=10717 A0 gather critical=power(46%) energy=86
t=10733 A0 gather critical=power(46%) energy=86
t=10757 A1 noop critical=power(46%) energy=90
t=10798 A1 process critical=power(45%) energy=96
t=10848 A1 deposit critical=power(44%) energy=100
t=10867 A1 process critical=power(48%) energy=100
t=10901 A1 deposit critical=power(47%) energy=100
t=10916 A1 process critical=power(49%) energy=100
t=10963 A1 deposit critical=power(48%) energy=100
t=10970 A1 process critical=power(50%) energy=100
t=11005 A1 deposit critical=power(50%) energy=100
t=11181 A1 gather critical=thermal(48%) energy=100
t=11201 A1 gather critical=thermal(48%) energy=99
t=11222 A1 gather critical=thermal(48%) energy=98
t=11247 A1 gather critical=thermal(48%) energy=97
t=11368 A0 noop critical=power(46%) energy=91
t=11378 A0 process critical=power(45%) energy=93
t=11423 A0 deposit critical=power(45%) energy=99
t=11438 A0 process critical=thermal(46%) energy=100
t=11476 A1 noop critical=thermal(45%) energy=91
t=11485 A0 deposit critical=thermal(45%) energy=100
t=11497 A1 process critical=thermal(45%) energy=94
t=11514 A0 process critical=thermal(45%) energy=100
t=11528 A1 deposit critical=thermal(45%) energy=98
t=11547 A1 process critical=thermal(47%) energy=100
t=11551 A0 deposit critical=thermal(46%) energy=100
t=11562 A0 process critical=thermal(46%) energy=100
t=11595 A1 deposit critical=thermal(46%) energy=100
t=11605 A0 deposit critical=thermal(48%) energy=100
t=11624 A1 process critical=thermal(48%) energy=100
t=11662 A1 deposit critical=thermal(47%) energy=100
t=11672 A1 process critical=thermal(49%) energy=100
t=11709 A1 deposit critical=thermal(49%) energy=100
t=11809 A0 gather critical=biofilter(50%) energy=100
t=11828 A0 gather critical=biofilter(50%) energy=99
t=11851 A0 gather critical=biofilter(49%) energy=98
t=11872 A0 gather critical=thermal(49%) energy=97
t=12017 A1 gather critical=thermal(48%) energy=100
t=12040 A1 gather critical=thermal(48%) energy=99
t=12074 A1 gather critical=thermal(47%) energy=99
t=12092 A1 gather critical=thermal(47%) energy=98
t=12108 A0 noop critical=thermal(47%) energy=91
t=12135 A0 process critical=thermal(47%) energy=95
t=12168 A0 deposit critical=thermal(46%) energy=99
t=12184 A0 process critical=biofilter(48%) energy=100
t=12216 A0 deposit critical=power(48%) energy=100
t=12235 A0 process critical=power(47%) energy=100
t=12275 A0 deposit critical=power(47%) energy=100
t=12284 A0 process critical=power(47%) energy=100
t=12320 A0 deposit critical=power(46%) energy=100
t=12478 A1 noop critical=power(43%) energy=90
t=12483 A1 process critical=power(43%) energy=91
t=12515 A1 deposit critical=power(43%) energy=95
t=12534 A1 process critical=power(42%) energy=98
t=12551 A0 gather critical=power(42%) energy=100
t=12572 A1 deposit critical=power(42%) energy=100
t=12584 A0 gather critical=power(42%) energy=100
t=12593 A1 process critical=power(41%) energy=100
t=12613 A0 gather critical=power(41%) energy=99
t=12629 A1 deposit critical=power(41%) energy=100
t=12643 A0 gather critical=power(41%) energy=99
t=12648 A1 process critical=power(41%) energy=100
t=12687 A1 deposit critical=power(40%) energy=100
t=12902 A0 noop critical=power(36%) energy=90
t=12903 A1 gather critical=power(36%) energy=100
t=12923 A0 process critical=power(36%) energy=93
t=12932 A1 gather critical=power(36%) energy=100
t=12951 A1 gather critical=power(36%) energy=99
t=12959 A0 deposit critical=power(35%) energy=98
t=12966 A0 process critical=power(41%) energy=99
t=12977 A1 gather critical=power(41%) energy=99
t=13004 A0 deposit critical=power(41%) energy=100
t=13019 A0 process critical=biofilter(44%) energy=100
t=13061 A0 deposit critical=power(44%) energy=100
t=13069 A0 process critical=biofilter(44%) energy=100
t=13102 A0 deposit critical=biofilter(44%) energy=100
t=13219 A1 noop critical=biofilter(43%) energy=90
t=13230 A1 process critical=biofilter(43%) energy=92
t=13266 A1 deposit critical=biofilter(43%) energy=96
t=13279 A1 process critical=biofilter(43%) energy=98
t=13312 A1 deposit critical=biofilter(43%) energy=100
t=13320 A1 process critical=biofilter(43%) energy=100
t=13366 A1 deposit critical=biofilter(43%) energy=100
t=13379 A1 process critical=biofilter(42%) energy=100
t=13390 A0 gather critical=biofilter(42%) energy=100
t=13414 A1 deposit critical=biofilter(42%) energy=100
t=13424 A0 gather critical=biofilter(42%) energy=99
t=13448 A0 gather critical=biofilter(42%) energy=99
t=13466 A0 gather critical=biofilter(42%) energy=98
t=13713 A1 gather critical=biofilter(41%) energy=100
t=13736 A1 gather critical=biofilter(41%) energy=99
t=13753 A1 gather critical=biofilter(41%) energy=99
t=13774 A1 gather critical=biofilter(41%) energy=98
t=13851 A0 noop critical=biofilter(40%) energy=91
t=13872 A0 process critical=biofilter(40%) energy=94
t=13912 A0 deposit critical=biofilter(40%) energy=99
t=13927 A0 process critical=power(42%) energy=100
t=13959 A0 deposit critical=power(41%) energy=100
t=13969 A0 process critical=power(41%) energy=100
t=14017 A0 deposit critical=power(40%) energy=100
t=14024 A0 process critical=power(40%) energy=100
t=14076 A0 deposit critical=power(39%) energy=100
t=14147 A1 noop critical=power(38%) energy=90
t=14148 A1 process critical=power(38%) energy=91
t=14185 A1 deposit critical=power(37%) energy=95
t=14204 A1 process critical=power(37%) energy=98
t=14238 A1 deposit critical=power(37%) energy=100
t=14256 A1 process critical=power(36%) energy=100
t=14294 A0 gather critical=power(36%) energy=100
t=14309 A1 deposit critical=power(35%) energy=100
t=14315 A0 gather critical=power(35%) energy=100
t=14324 A1 process critical=power(35%) energy=100
t=14338 A0 gather critical=power(35%) energy=99
t=14356 A1 deposit critical=power(35%) energy=100
t=14357 A0 gather critical=power(35%) energy=99
t=14618 A0 noop critical=power(30%) energy=90
t=14631 A0 process critical=power(30%) energy=92
t=14665 A0 deposit critical=power(29%) energy=96
t=14669 A0 process critical=power(35%) energy=97
t=14701 A0 deposit critical=power(35%) energy=100
t=14708 A0 process critical=power(37%) energy=100
t=14740 A0 deposit critical=power(36%) energy=100
t=14753 A0 process critical=power(38%) energy=100
t=14766 A1 gather critical=power(38%) energy=87
t=14795 A1 gather critical=power(37%) energy=87
t=14808 A0 deposit critical=power(37%) energy=100
t=14824 A1 gather critical=power(39%) energy=86
t=14852 A1 gather critical=power(38%) energy=86
t=15006 A0 gather critical=power(36%) energy=100
t=15026 A0 gather critical=power(36%) energy=100
t=15043 A0 gather critical=power(35%) energy=99
t=15282 A0 noop critical=power(31%) energy=90
t=15290 A0 process critical=power(31%) energy=91
t=15324 A0 deposit critical=power(31%) energy=96
t=15351 A0 process critical=power(34%) energy=100
t=15390 A0 deposit critical=power(34%) energy=100
t=15395 A0 process critical=power(36%) energy=100
t=15432 A0 deposit critical=power(35%) energy=100
t=15471 A1 noop critical=power(36%) energy=92
t=15476 A1 process critical=power(36%) energy=92
t=15513 A1 deposit critical=power(36%) energy=97
t=15520 A1 process critical=power(39%) energy=98
t=15551 A1 deposit critical=power(39%) energy=100
t=15574 A1 process critical=power(43%) energy=100
t=15607 A1 deposit critical=power(42%) energy=100
t=15621 A1 process critical=thermal(44%) energy=100
t=15636 A0 gather critical=thermal(44%) energy=100
t=15658 A1 deposit critical=thermal(43%) energy=100
t=15674 A0 gather critical=thermal(43%) energy=100
t=15699 A0 gather critical=thermal(43%) energy=99
t=15721 A0 gather critical=thermal(43%) energy=99
t=15848 A1 gather critical=thermal(42%) energy=100
t=15872 A1 gather critical=thermal(41%) energy=99
t=15894 A1 gather critical=thermal(41%) energy=98
t=15916 A1 gather critical=thermal(41%) energy=97
t=15986 A0 noop critical=thermal(40%) energy=92
t=16000 A0 process critical=thermal(40%) energy=94
t=16032 A0 deposit critical=thermal(40%) energy=98
t=16053 A0 process critical=thermal(39%) energy=100
t=16087 A0 deposit critical=thermal(39%) energy=100
t=16095 A0 process critical=thermal(39%) energy=100
t=16135 A1 noop critical=thermal(39%) energy=91
t=16153 A0 deposit critical=thermal(38%) energy=100
t=16167 A1 process critical=thermal(38%) energy=96
t=16185 A0 process critical=thermal(38%) energy=100
t=16217 A1 deposit critical=thermal(38%) energy=100
t=16222 A0 deposit critical=thermal(42%) energy=100
t=16229 A1 process critical=thermal(42%) energy=100
t=16271 A1 deposit critical=thermal(41%) energy=100
t=16287 A1 process critical=thermal(43%) energy=100
t=16337 A1 deposit critical=thermal(43%) energy=100
t=16347 A1 process critical=thermal(45%) energy=100
t=16387 A1 deposit critical=thermal(44%) energy=100
t=16405 A0 gather critical=thermal(46%) energy=100
t=16438 A0 gather critical=thermal(46%) energy=99
t=16459 A0 gather critical=thermal(45%) energy=98
t=16480 A0 gather critical=thermal(45%) energy=97
t=16562 A1 gather critical=power(44%) energy=100
t=16590 A1 gather critical=power(44%) energy=99
t=16617 A1 gather critical=power(43%) energy=98
t=16640 A1 gather critical=power(43%) energy=97
t=16714 A0 noop critical=power(42%) energy=91
t=16724 A0 process critical=power(42%) energy=93
t=16767 A0 deposit critical=power(41%) energy=98
t=16786 A0 process critical=power(41%) energy=100
t=16821 A0 deposit critical=power(40%) energy=100
t=16831 A0 process critical=power(40%) energy=100
t=16881 A1 noop critical=power(39%) energy=92
t=16882 A0 deposit critical=power(39%) energy=100
t=16891 A1 process critical=power(39%) energy=94
t=16905 A0 process critical=power(39%) energy=100
t=16927 A1 deposit critical=power(38%) energy=99
t=16937 A1 process critical=power(38%) energy=100
t=16943 A0 deposit critical=power(38%) energy=100
t=16978 A1 deposit critical=power(38%) energy=100
t=16988 A1 process critical=power(37%) energy=100
t=17022 A1 deposit critical=power(37%) energy=100
t=17030 A1 process critical=power(37%) energy=100
t=17066 A1 deposit critical=power(36%) energy=100
t=17156 A0 gather critical=power(35%) energy=100
t=17185 A0 gather critical=power(34%) energy=100
t=17301 A1 gather critical=power(32%) energy=100
t=17433 A0 noop critical=power(30%) energy=92
t=17444 A0 process critical=power(30%) energy=93
t=17477 A0 deposit critical=power(29%) energy=98
t=17501 A0 process critical=power(35%) energy=100
t=17541 A1 noop critical=power(34%) energy=91
t=17555 A0 deposit critical=power(34%) energy=100
t=17559 A1 process critical=power(36%) energy=94
t=17594 A1 deposit critical=power(35%) energy=98
t=17768 A0 gather critical=power(35%) energy=100
t=17807 A0 gather critical=power(34%) energy=100
t=17821 A1 gather critical=power(34%) energy=100
t=17835 A0 gather critical=power(34%) energy=99
t=17844 A1 gather critical=power(33%) energy=100
t=17863 A0 gather critical=power(33%) energy=99
t=17884 A1 gather critical=power(33%) energy=99
t=17902 A1 gather critical=power(32%) energy=99
