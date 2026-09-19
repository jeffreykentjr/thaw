## H. HEADER
t=0-12808 unit_id=econ-screen-v1/heuristic_E133B50_k32/s1_a1 controller=heuristic condition=heuristic_E133B50_k32 config=econ_m133_b50_1x arm=k32 K=32 jitter_cv=0.5 seed=1
t=0-12808 outcome=loss survival=12808/18000 realized_gap=44.88 cv=0.93 dispatches=286 log_steps=248 deposits(bin)=72
t=0-12808 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-12808 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12808 digest_version=1.1 est_tokens=4796 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=9 B=15 (OBS t=2012) I=100.0
t=3600 20% T=16 P=20 B=14 (OBS t=3530) I=100.0
t=5400 30% T=15 P=4 B=23 (OBS t=5501) I=100.0
t=7200 40% T=8 P=17 B=20 (OBS t=7008) I=76.9
t=9000 50% T=7 P=13 B=15 (OBS t=9000) I=76.9
t=10800 60% T=6 P=3 B=11 (OBS t=11022) I=76.9
t=12600 70% T=0 P=4 B=7 (OBS t=12519) I=20.9
t=1534 power first <= 25% (controller critical= readout)
t=3410 biofilter first <= 25% (controller critical= readout)
t=4282 thermal first <= 25% (controller critical= readout)
t=5501 power first <= 10% (controller critical= readout)
t=6065 power first <= 0% (controller critical= readout)
t=9546 thermal first <= 10% (controller critical= readout)
t=12168 thermal first <= 0% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=12808 integrity floor 0.00
t=12808 DEATH killing lane (last critical readout): thermal (0% at t=12792)

## T. TRIP/CYCLE TABLE
t=21-1267 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 546t in 5 spans
t=1267-2540 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 476t in 5 spans
t=2540-3965 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 405t in 4 spans
t=3965-5296 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 536t in 5 spans
t=5296-6741 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 447t in 4 spans
t=6741-7927 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 507t in 5 spans
t=7927-9385 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 618t in 5 spans
t=9385-10627 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 433t in 5 spans
t=10627-11977 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 441t in 5 spans
t=11977-12820 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x1 | idle 66t in 1 spans
t=0-12808 A0 SUMMARY cycles=10 gathers/trip={4: 10} zone_lanes={'T': 20, 'P': 16, 'B/T': 4} mean_cycle=1280t idle=4475t (34.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 40, 'noop': 10, 'process': 37, 'deposit': 36}
t=74-1310 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 524t in 5 spans
t=1310-2564 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 465t in 5 spans
t=2564-4029 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 423t in 4 spans
t=4029-5332 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 513t in 5 spans
t=5332-6807 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 506t in 5 spans
t=6807-7988 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 491t in 5 spans
t=7988-9435 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 642t in 5 spans
t=9435-10706 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 483t in 5 spans
t=10706-12021 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 427t in 5 spans
t=12021-12820 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x1 | idle 80t in 1 spans
t=0-12808 A1 SUMMARY cycles=10 gathers/trip={4: 10} zone_lanes={'T': 20, 'P': 16, 'B/T': 4} mean_cycle=1275t idle=4608t (36.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 40, 'noop': 10, 'process': 37, 'deposit': 36}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5976-6206 E.2 integrity 100.0->76.9 (declining)
t=6065 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=11329-11485 E.4 integrity 76.9->61.2 (declining)
t=12168 E.5 thermal at 0% (offline) per controller critical= readout | agents: A0 Z2 noop, A1 Z2 move
t=12201-12808 E.6 integrity 61.2->0.0 (declining)
t=12820 E.7 end of metrics log outcome=loss
t=11845-12808 TERMINAL SEGMENT (last 15 logged steps):
t=11845 A1 process critical=thermal(4%) energy=100
t=11875 A0 deposit critical=thermal(3%) energy=100
t=11893 A1 deposit critical=thermal(3%) energy=100
t=12132 A0 gather critical=thermal(1%) energy=100
t=12168 A1 gather critical=thermal(0%) energy=100
t=12195 A0 gather critical=thermal(0%) energy=99
t=12204 A1 gather critical=thermal(0%) energy=99
t=12236 A0 gather critical=thermal(0%) energy=98
t=12274 A1 gather critical=thermal(0%) energy=98
t=12334 A0 gather critical=thermal(0%) energy=97
t=12359 A1 gather critical=thermal(0%) energy=97
t=12685 A0 noop critical=thermal(0%) energy=91
t=12712 A1 noop critical=thermal(0%) energy=91
t=12751 A0 process critical=thermal(0%) energy=93
t=12792 A1 process critical=thermal(0%) energy=94

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=33 {'noop': 4, 'process': 11, 'deposit': 10, 'gather': 8} bin_action_starts=23 | per-agent A0:17 A1:16
t=3600-5400 log_steps=37 {'deposit': 14, 'process': 13, 'gather': 8, 'noop': 2} bin_action_starts=27 | per-agent A0:18 A1:19
t=5400-7200 log_steps=34 {'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=30 | per-agent A0:17 A1:17
t=7200-9000 log_steps=36 {'noop': 4, 'process': 12, 'deposit': 12, 'gather': 8} bin_action_starts=24 | per-agent A0:18 A1:18
t=9000-10800 log_steps=34 {'process': 12, 'deposit': 12, 'gather': 8, 'noop': 2} bin_action_starts=26 | per-agent A0:17 A1:17
t=10800-12600 log_steps=34 {'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=30 | per-agent A0:17 A1:17
t=12600-14400 log_steps=4 {'noop': 2, 'process': 2} bin_action_starts=2 | per-agent A0:2 A1:2
t=0-12808 critical-lane priority flips per 1000 ticks: 0:4 2000:1 3000:1 4000:1 6000:1 7000:1 8000:1 10000:1 11000:1
t=0-12808 gathers in a zone not serving the critical lane at dispatch: 0/80

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=54 A1 move_to critical=thermal(39%) energy=100
t=162 A0 gather critical=thermal(38%) energy=100
t=210 A0 gather critical=thermal(38%) energy=99
t=226 A1 gather critical=thermal(38%) energy=100
t=235 A0 gather critical=thermal(38%) energy=98
t=270 A1 gather critical=thermal(37%) energy=99
t=304 A0 gather critical=thermal(37%) energy=97
t=345 A1 gather critical=thermal(37%) energy=98
t=394 A1 gather critical=thermal(36%) energy=97
t=581 A0 noop critical=thermal(34%) energy=94
t=616 A0 process critical=thermal(34%) energy=99
t=646 A1 noop critical=thermal(34%) energy=94
t=698 A0 deposit critical=thermal(33%) energy=100
t=733 A1 process critical=biofilter(37%) energy=100
t=780 A0 process critical=thermal(36%) energy=100
t=806 A1 deposit critical=thermal(36%) energy=100
t=841 A1 process critical=biofilter(36%) energy=100
t=889 A0 deposit critical=power(35%) energy=100
t=932 A1 deposit critical=power(35%) energy=100
t=966 A0 process critical=power(34%) energy=100
t=981 A1 process critical=power(34%) energy=100
t=1020 A0 deposit critical=power(33%) energy=100
t=1053 A1 deposit critical=power(33%) energy=100
t=1097 A0 process critical=power(32%) energy=100
t=1132 A1 process critical=power(31%) energy=100
t=1181 A0 deposit critical=power(31%) energy=100
t=1212 A1 deposit critical=power(30%) energy=100
t=1450 A0 gather critical=power(26%) energy=100
t=1492 A1 gather critical=power(26%) energy=100
t=1534 A0 gather critical=power(25%) energy=100
t=1562 A1 gather critical=power(24%) energy=100
t=1569 A0 gather critical=power(24%) energy=99
t=1616 A1 gather critical=power(23%) energy=99
t=1641 A0 gather critical=power(23%) energy=99
t=1684 A1 gather critical=power(22%) energy=99
t=1924 A0 noop critical=power(18%) energy=91
t=1959 A1 noop critical=power(18%) energy=92
t=1996 A0 process critical=power(17%) energy=100
t=2012 A1 process critical=power(17%) energy=100
t=2053 A0 deposit critical=power(16%) energy=100
t=2103 A1 deposit critical=power(22%) energy=100
t=2128 A0 process critical=power(27%) energy=100
t=2137 A1 process critical=power(27%) energy=100
t=2201 A0 deposit critical=power(26%) energy=100
t=2205 A1 deposit critical=biofilter(30%) energy=100
t=2236 A0 process critical=biofilter(30%) energy=100
t=2252 A1 process critical=biofilter(30%) energy=100
t=2282 A0 deposit critical=biofilter(30%) energy=100
t=2310 A1 deposit critical=biofilter(29%) energy=100
t=2342 A0 process critical=biofilter(29%) energy=100
t=2398 A1 process critical=biofilter(29%) energy=100
t=2437 A0 deposit critical=biofilter(29%) energy=100
t=2490 A1 deposit critical=biofilter(29%) energy=100
t=2793 A0 gather critical=biofilter(27%) energy=100
t=2823 A1 gather critical=biofilter(27%) energy=100
t=2875 A0 gather critical=biofilter(27%) energy=99
t=2909 A1 gather critical=biofilter(27%) energy=99
t=2941 A0 gather critical=biofilter(26%) energy=99
t=2979 A1 gather critical=biofilter(26%) energy=99
t=2982 A0 gather critical=biofilter(26%) energy=98
t=3034 A1 gather critical=biofilter(26%) energy=98
t=3410 A0 noop critical=biofilter(24%) energy=92
t=3420 A0 process critical=biofilter(24%) energy=94
t=3447 A1 noop critical=biofilter(24%) energy=92
t=3466 A1 process critical=biofilter(24%) energy=95
t=3487 A0 deposit critical=biofilter(24%) energy=100
t=3530 A0 process critical=biofilter(28%) energy=100
t=3564 A1 deposit critical=biofilter(28%) energy=100
t=3605 A0 deposit critical=biofilter(31%) energy=100
t=3656 A1 process critical=thermal(31%) energy=100
t=3706 A0 process critical=thermal(31%) energy=100
t=3716 A1 deposit critical=thermal(31%) energy=100
t=3757 A1 process critical=thermal(30%) energy=100
t=3761 A0 deposit critical=thermal(30%) energy=100
t=3792 A0 process critical=thermal(30%) energy=100
t=3855 A1 deposit critical=thermal(29%) energy=100
t=3884 A0 deposit critical=thermal(29%) energy=100
t=3910 A1 process critical=thermal(29%) energy=100
t=3977 A1 deposit critical=thermal(28%) energy=100
t=4124 A0 gather critical=thermal(27%) energy=100
t=4153 A0 gather critical=thermal(26%) energy=99
t=4190 A1 gather critical=thermal(26%) energy=100
t=4233 A0 gather critical=thermal(26%) energy=98
t=4282 A1 gather critical=thermal(25%) energy=99
t=4320 A0 gather critical=thermal(25%) energy=97
t=4363 A1 gather critical=thermal(24%) energy=98
t=4406 A1 gather critical=thermal(24%) energy=97
t=4620 A0 noop critical=thermal(22%) energy=95
t=4679 A1 noop critical=thermal(21%) energy=98
t=4733 A0 process critical=power(20%) energy=100
t=4754 A1 process critical=power(20%) energy=100
t=4785 A0 deposit critical=power(20%) energy=100
t=4794 A1 deposit critical=power(19%) energy=100
t=4808 A0 process critical=power(19%) energy=100
t=4843 A1 process critical=power(19%) energy=100
t=4875 A0 deposit critical=power(18%) energy=100
t=4922 A1 deposit critical=power(17%) energy=100
t=4974 A0 process critical=power(16%) energy=100
t=5019 A1 process critical=power(16%) energy=100
t=5072 A0 deposit critical=power(15%) energy=100
t=5095 A1 deposit critical=power(14%) energy=100
t=5109 A0 process critical=power(14%) energy=100
t=5149 A1 process critical=power(14%) energy=100
t=5224 A0 deposit critical=power(12%) energy=100
t=5262 A1 deposit critical=power(12%) energy=100
t=5501 A0 gather critical=power(8%) energy=100
t=5546 A1 gather critical=power(7%) energy=100
t=5583 A0 gather critical=power(6%) energy=100
t=5647 A1 gather critical=power(5%) energy=100
t=5672 A0 gather critical=power(5%) energy=99
t=5693 A1 gather critical=power(5%) energy=99
t=5755 A0 gather critical=power(4%) energy=99
t=5773 A1 gather critical=power(3%) energy=99
t=6065 A0 noop critical=power(0%) energy=90
t=6066 A0 process critical=power(0%) energy=90
t=6117 A1 noop critical=power(0%) energy=93
t=6178 A1 process critical=power(0%) energy=100
t=6206 A0 deposit critical=power(0%) energy=100
t=6220 A0 process critical=power(6%) energy=100
t=6283 A1 deposit critical=power(5%) energy=100
t=6322 A0 deposit critical=power(10%) energy=100
t=6377 A1 process critical=power(15%) energy=100
t=6399 A0 process critical=power(15%) energy=100
t=6435 A1 deposit critical=power(14%) energy=100
t=6486 A0 deposit critical=power(19%) energy=100
t=6532 A1 process critical=thermal(21%) energy=100
t=6559 A0 process critical=thermal(20%) energy=100
t=6609 A1 deposit critical=thermal(20%) energy=100
t=6626 A0 deposit critical=thermal(20%) energy=100
t=6687 A1 process critical=thermal(19%) energy=100
t=6751 A1 deposit critical=thermal(18%) energy=100
t=6893 A0 gather critical=thermal(17%) energy=100
t=6923 A0 gather critical=thermal(17%) energy=99
t=6949 A1 gather critical=thermal(17%) energy=100
t=6990 A0 gather critical=thermal(16%) energy=98
t=7008 A1 gather critical=thermal(16%) energy=99
t=7013 A0 gather critical=thermal(16%) energy=97
t=7058 A1 gather critical=thermal(15%) energy=98
t=7134 A1 gather critical=thermal(15%) energy=97
t=7280 A0 noop critical=thermal(13%) energy=90
t=7320 A0 process critical=thermal(13%) energy=96
t=7357 A1 noop critical=thermal(12%) energy=92
t=7398 A0 deposit critical=thermal(12%) energy=100
t=7424 A1 process critical=thermal(16%) energy=100
t=7457 A0 process critical=thermal(15%) energy=100
t=7467 A1 deposit critical=thermal(15%) energy=100
t=7507 A1 process critical=thermal(17%) energy=100
t=7526 A0 deposit critical=thermal(17%) energy=100
t=7551 A0 process critical=thermal(18%) energy=100
t=7594 A1 deposit critical=thermal(18%) energy=100
t=7641 A0 deposit critical=thermal(20%) energy=100
t=7657 A1 process critical=thermal(21%) energy=100
t=7721 A0 process critical=thermal(21%) energy=100
t=7744 A1 deposit critical=thermal(21%) energy=100
t=7789 A1 process critical=power(22%) energy=100
t=7836 A0 deposit critical=power(21%) energy=100
t=7872 A1 deposit critical=power(21%) energy=100
t=8127 A0 gather critical=power(16%) energy=100
t=8162 A1 gather critical=power(16%) energy=100
t=8179 A0 gather critical=power(16%) energy=100
t=8201 A1 gather critical=power(15%) energy=100
t=8228 A0 gather critical=power(15%) energy=99
t=8271 A1 gather critical=power(14%) energy=99
t=8309 A0 gather critical=power(14%) energy=99
t=8357 A1 gather critical=power(13%) energy=99
t=8627 A0 noop critical=power(8%) energy=94
t=8653 A1 noop critical=power(8%) energy=91
t=8710 A0 process critical=power(7%) energy=100
t=8764 A1 process critical=power(6%) energy=100
t=8807 A0 deposit critical=power(5%) energy=100
t=8842 A1 deposit critical=power(11%) energy=100
t=8891 A0 process critical=thermal(15%) energy=100
t=8922 A1 process critical=thermal(15%) energy=100
t=8961 A0 deposit critical=thermal(14%) energy=100
t=8999 A1 deposit critical=thermal(14%) energy=100
t=9032 A0 process critical=thermal(14%) energy=100
t=9090 A1 process critical=thermal(13%) energy=100
t=9150 A0 deposit critical=thermal(13%) energy=100
t=9203 A1 deposit critical=thermal(12%) energy=100
t=9204 A0 process critical=thermal(12%) energy=100
t=9265 A1 process critical=thermal(11%) energy=100
t=9308 A0 deposit critical=thermal(11%) energy=100
t=9333 A1 deposit critical=thermal(11%) energy=100
t=9546 A0 gather critical=thermal(9%) energy=100
t=9579 A1 gather critical=thermal(8%) energy=100
t=9624 A0 gather critical=thermal(8%) energy=99
t=9655 A1 gather critical=thermal(7%) energy=99
t=9673 A0 gather critical=thermal(7%) energy=98
t=9695 A1 gather critical=thermal(7%) energy=98
t=9725 A0 gather critical=thermal(7%) energy=97
t=9762 A1 gather critical=thermal(6%) energy=97
t=10054 A0 noop critical=thermal(3%) energy=95
t=10083 A1 noop critical=thermal(3%) energy=97
t=10106 A0 process critical=thermal(3%) energy=100
t=10116 A1 process critical=thermal(3%) energy=100
t=10147 A0 deposit critical=thermal(3%) energy=100
t=10199 A1 deposit critical=thermal(6%) energy=100
t=10227 A0 process critical=thermal(8%) energy=100
t=10270 A1 process critical=thermal(7%) energy=100
t=10313 A0 deposit critical=thermal(7%) energy=100
t=10351 A1 deposit critical=thermal(8%) energy=100
t=10400 A0 process critical=thermal(10%) energy=100
t=10430 A1 process critical=thermal(10%) energy=100
t=10449 A0 deposit critical=thermal(10%) energy=100
t=10462 A0 process critical=thermal(11%) energy=100
t=10509 A1 deposit critical=thermal(11%) energy=100
t=10535 A0 deposit critical=thermal(13%) energy=100
t=10562 A1 process critical=power(13%) energy=100
t=10626 A1 deposit critical=power(12%) energy=100
t=10824 A0 gather critical=power(8%) energy=100
t=10859 A0 gather critical=power(8%) energy=100
t=10891 A1 gather critical=power(7%) energy=100
t=10926 A0 gather critical=power(7%) energy=99
t=10958 A1 gather critical=power(6%) energy=100
t=10996 A0 gather critical=power(5%) energy=99
t=11022 A1 gather critical=power(5%) energy=99
t=11104 A1 gather critical=power(4%) energy=99
t=11307 A0 noop critical=power(0%) energy=94
t=11355 A0 process critical=power(0%) energy=100
t=11389 A1 noop critical=power(0%) energy=93
t=11415 A1 process critical=power(0%) energy=97
t=11485 A0 deposit critical=power(0%) energy=100
t=11525 A1 deposit critical=power(5%) energy=100
t=11526 A0 process critical=thermal(7%) energy=100
t=11564 A1 process critical=thermal(6%) energy=100
t=11583 A0 deposit critical=thermal(6%) energy=100
t=11630 A0 process critical=thermal(6%) energy=100
t=11674 A1 deposit critical=thermal(5%) energy=100
t=11718 A0 deposit critical=thermal(5%) energy=100
t=11744 A1 process critical=thermal(5%) energy=100
t=11783 A0 process critical=thermal(4%) energy=100
t=11810 A1 deposit critical=thermal(4%) energy=100
t=11845 A1 process critical=thermal(4%) energy=100
t=11875 A0 deposit critical=thermal(3%) energy=100
t=11893 A1 deposit critical=thermal(3%) energy=100
t=12132 A0 gather critical=thermal(1%) energy=100
t=12168 A1 gather critical=thermal(0%) energy=100
t=12195 A0 gather critical=thermal(0%) energy=99
t=12204 A1 gather critical=thermal(0%) energy=99
t=12236 A0 gather critical=thermal(0%) energy=98
t=12274 A1 gather critical=thermal(0%) energy=98
t=12334 A0 gather critical=thermal(0%) energy=97
t=12359 A1 gather critical=thermal(0%) energy=97
t=12685 A0 noop critical=thermal(0%) energy=91
t=12712 A1 noop critical=thermal(0%) energy=91
t=12751 A0 process critical=thermal(0%) energy=93
t=12792 A1 process critical=thermal(0%) energy=94
