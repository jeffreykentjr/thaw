## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k32/s1_a1 controller=heuristic condition=heuristic_L0_k32 config=level0_1x arm=k32 K=32 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=41.70 cv=0.87 dispatches=432 log_steps=374 deposits(bin)=112
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=6602 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=17 (OBS t=2012) I=100.0
t=3600 20% T=21 P=27 B=16 (OBS t=3530) I=100.0
t=5400 30% T=22 P=15 B=27 (OBS t=5501) I=100.0
t=7200 40% T=17 P=30 B=24 (OBS t=7008) I=100.0
t=9000 50% T=22 P=18 B=20 (OBS t=9000) I=100.0
t=10800 60% T=19 P=25 B=17 (OBS t=11022) I=100.0
t=12600 70% T=15 P=16 B=30 (OBS t=12519) I=100.0
t=14400 80% T=15 P=17 B=27 (OBS t=14520) I=100.0
t=16200 90% T=17 P=11 B=24 (OBS t=16024) I=100.0
t=18000 100% T=10 P=14 B=21 (OBS t=18021) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=733 biofilter first <= 25% (controller critical= readout)
t=1132 power first <= 25% (controller critical= readout)
t=13520 power first <= 10% (controller critical= readout)
t=17735 thermal first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1267 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 546t in 5 spans
t=1267-2540 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 476t in 5 spans
t=2540-3965 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 405t in 4 spans
t=3965-5296 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 536t in 5 spans
t=5296-6707 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 501t in 4 spans
t=6707-7988 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 491t in 5 spans
t=7988-9328 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 620t in 5 spans
t=9328-10582 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 440t in 5 spans
t=10582-11895 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 366t in 5 spans
t=11895-12911 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 373t in 5 spans
t=12911-14076 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 416t in 5 spans
t=14076-15043 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 340t in 5 spans
t=15043-16209 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 395t in 5 spans
t=16209-17413 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 381t in 5 spans
t=17413-18000 A0.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'T': 28, 'P': 24, 'B/T': 8} mean_cycle=1199t idle=6286t (34.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 60, 'noop': 15, 'process': 56, 'deposit': 56}
t=74-1310 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 524t in 5 spans
t=1310-2564 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 465t in 5 spans
t=2564-4029 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 423t in 4 spans
t=4029-5332 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 513t in 5 spans
t=5332-6741 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 484t in 5 spans
t=6741-8073 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 535t in 5 spans
t=8073-9385 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 592t in 5 spans
t=9385-10646 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 400t in 4 spans
t=10646-12022 A1.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 342t in 4 spans
t=12022-13036 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 345t in 5 spans
t=13036-14207 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 380t in 5 spans
t=14207-15351 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 363t in 4 spans
t=15351-16429 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 360t in 5 spans
t=16429-17472 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 353t in 5 spans
t=17472-18000 A1.C15 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t
t=0-18000 A1 SUMMARY cycles=15 gathers/trip={2: 1, 4: 14} zone_lanes={'T': 26, 'P': 24, 'B/T': 8} mean_cycle=1195t idle=6133t (34.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 58, 'noop': 15, 'process': 56, 'deposit': 56}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17364-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17364 A0 deposit critical=thermal(12%) energy=100
t=17434 A1 deposit critical=thermal(12%) energy=100
t=17554 A0 gather critical=thermal(11%) energy=100
t=17597 A0 gather critical=thermal(11%) energy=99
t=17653 A1 gather critical=thermal(11%) energy=100
t=17663 A0 gather critical=thermal(11%) energy=98
t=17682 A1 gather critical=thermal(11%) energy=99
t=17735 A0 gather critical=thermal(10%) energy=97
t=17952 A1 noop critical=thermal(10%) energy=93
t=17973 A0 noop critical=thermal(10%) energy=93

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=33 {'noop': 4, 'process': 11, 'deposit': 10, 'gather': 8} bin_action_starts=23 | per-agent A0:17 A1:16
t=3600-5400 log_steps=37 {'deposit': 14, 'process': 13, 'gather': 8, 'noop': 2} bin_action_starts=27 | per-agent A0:18 A1:19
t=5400-7200 log_steps=34 {'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=30 | per-agent A0:17 A1:17
t=7200-9000 log_steps=37 {'noop': 4, 'process': 13, 'deposit': 12, 'gather': 8} bin_action_starts=25 | per-agent A0:19 A1:18
t=9000-10800 log_steps=33 {'deposit': 12, 'process': 11, 'gather': 8, 'noop': 2} bin_action_starts=25 | per-agent A0:16 A1:17
t=10800-12600 log_steps=40 {'gather': 16, 'noop': 4, 'process': 10, 'deposit': 10} bin_action_starts=32 | per-agent A0:22 A1:18
t=12600-14400 log_steps=43 {'process': 14, 'deposit': 14, 'gather': 13, 'noop': 2} bin_action_starts=34 | per-agent A0:21 A1:22
t=14400-16200 log_steps=43 {'gather': 11, 'noop': 4, 'process': 14, 'deposit': 14} bin_action_starts=31 | per-agent A0:22 A1:21
t=16200-18000 log_steps=38 {'process': 10, 'deposit': 10, 'gather': 14, 'noop': 4} bin_action_starts=31 | per-agent A0:18 A1:20
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 6000:1 8000:1 10000:1 11000:1 12000:1 13000:1 14000:1 17000:3
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/118

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=54 A1 move_to critical=thermal(20%) energy=100
t=162 A0 gather critical=thermal(19%) energy=100
t=210 A0 gather critical=thermal(19%) energy=99
t=226 A1 gather critical=thermal(19%) energy=100
t=235 A0 gather critical=thermal(19%) energy=98
t=270 A1 gather critical=thermal(19%) energy=99
t=304 A0 gather critical=thermal(19%) energy=97
t=345 A1 gather critical=thermal(19%) energy=98
t=394 A1 gather critical=thermal(19%) energy=97
t=581 A0 noop critical=thermal(18%) energy=94
t=616 A0 process critical=thermal(18%) energy=99
t=646 A1 noop critical=thermal(18%) energy=94
t=698 A0 deposit critical=thermal(17%) energy=100
t=733 A1 process critical=biofilter(19%) energy=100
t=780 A0 process critical=biofilter(19%) energy=100
t=806 A1 deposit critical=biofilter(19%) energy=100
t=841 A1 process critical=biofilter(19%) energy=100
t=889 A0 deposit critical=biofilter(18%) energy=100
t=932 A1 deposit critical=biofilter(18%) energy=100
t=966 A0 process critical=biofilter(18%) energy=100
t=981 A1 process critical=biofilter(18%) energy=100
t=1020 A0 deposit critical=biofilter(18%) energy=100
t=1053 A1 deposit critical=biofilter(18%) energy=100
t=1097 A0 process critical=biofilter(18%) energy=100
t=1132 A1 process critical=power(18%) energy=100
t=1181 A0 deposit critical=power(18%) energy=100
t=1212 A1 deposit critical=power(18%) energy=100
t=1450 A0 gather critical=power(16%) energy=100
t=1492 A1 gather critical=power(16%) energy=100
t=1534 A0 gather critical=power(16%) energy=100
t=1562 A1 gather critical=power(15%) energy=100
t=1569 A0 gather critical=power(15%) energy=99
t=1616 A1 gather critical=power(15%) energy=99
t=1641 A0 gather critical=power(15%) energy=99
t=1684 A1 gather critical=power(15%) energy=99
t=1924 A0 noop critical=power(13%) energy=91
t=1959 A1 noop critical=power(13%) energy=92
t=1996 A0 process critical=power(13%) energy=100
t=2012 A1 process critical=power(13%) energy=100
t=2053 A0 deposit critical=power(12%) energy=100
t=2103 A1 deposit critical=power(15%) energy=100
t=2128 A0 process critical=biofilter(16%) energy=100
t=2137 A1 process critical=biofilter(16%) energy=100
t=2201 A0 deposit critical=biofilter(16%) energy=100
t=2205 A1 deposit critical=biofilter(16%) energy=100
t=2236 A0 process critical=biofilter(16%) energy=100
t=2252 A1 process critical=biofilter(16%) energy=100
t=2282 A0 deposit critical=biofilter(16%) energy=100
t=2310 A1 deposit critical=biofilter(16%) energy=100
t=2342 A0 process critical=biofilter(16%) energy=100
t=2398 A1 process critical=biofilter(16%) energy=100
t=2437 A0 deposit critical=biofilter(16%) energy=100
t=2490 A1 deposit critical=biofilter(16%) energy=100
t=2793 A0 gather critical=biofilter(15%) energy=100
t=2823 A1 gather critical=biofilter(15%) energy=100
t=2875 A0 gather critical=biofilter(15%) energy=99
t=2909 A1 gather critical=biofilter(15%) energy=99
t=2941 A0 gather critical=biofilter(15%) energy=99
t=2979 A1 gather critical=biofilter(15%) energy=99
t=2982 A0 gather critical=biofilter(15%) energy=98
t=3034 A1 gather critical=biofilter(15%) energy=98
t=3410 A0 noop critical=biofilter(14%) energy=92
t=3420 A0 process critical=biofilter(14%) energy=94
t=3447 A1 noop critical=biofilter(14%) energy=92
t=3466 A1 process critical=biofilter(14%) energy=95
t=3487 A0 deposit critical=biofilter(14%) energy=100
t=3530 A0 process critical=biofilter(16%) energy=100
t=3564 A1 deposit critical=biofilter(16%) energy=100
t=3605 A0 deposit critical=biofilter(18%) energy=100
t=3656 A1 process critical=biofilter(20%) energy=100
t=3706 A0 process critical=biofilter(20%) energy=100
t=3716 A1 deposit critical=biofilter(20%) energy=100
t=3757 A1 process critical=thermal(20%) energy=100
t=3761 A0 deposit critical=thermal(20%) energy=100
t=3792 A0 process critical=thermal(20%) energy=100
t=3855 A1 deposit critical=thermal(20%) energy=100
t=3884 A0 deposit critical=thermal(19%) energy=100
t=3910 A1 process critical=thermal(19%) energy=100
t=3977 A1 deposit critical=thermal(19%) energy=100
t=4124 A0 gather critical=thermal(19%) energy=100
t=4153 A0 gather critical=thermal(18%) energy=99
t=4190 A1 gather critical=thermal(18%) energy=100
t=4233 A0 gather critical=thermal(18%) energy=98
t=4282 A1 gather critical=thermal(18%) energy=99
t=4320 A0 gather critical=thermal(18%) energy=97
t=4363 A1 gather critical=thermal(18%) energy=98
t=4406 A1 gather critical=thermal(17%) energy=97
t=4620 A0 noop critical=thermal(17%) energy=95
t=4679 A1 noop critical=thermal(16%) energy=98
t=4733 A0 process critical=thermal(16%) energy=100
t=4754 A1 process critical=thermal(16%) energy=100
t=4785 A0 deposit critical=thermal(16%) energy=100
t=4794 A1 deposit critical=thermal(18%) energy=100
t=4808 A0 process critical=thermal(19%) energy=100
t=4843 A1 process critical=thermal(19%) energy=100
t=4875 A0 deposit critical=thermal(19%) energy=100
t=4922 A1 deposit critical=power(19%) energy=100
t=4974 A0 process critical=power(18%) energy=100
t=5019 A1 process critical=power(18%) energy=100
t=5072 A0 deposit critical=power(18%) energy=100
t=5095 A1 deposit critical=power(18%) energy=100
t=5109 A0 process critical=power(18%) energy=100
t=5149 A1 process critical=power(17%) energy=100
t=5224 A0 deposit critical=power(17%) energy=100
t=5262 A1 deposit critical=power(17%) energy=100
t=5501 A0 gather critical=power(15%) energy=100
t=5546 A1 gather critical=power(15%) energy=100
t=5583 A0 gather critical=power(15%) energy=100
t=5647 A1 gather critical=power(14%) energy=100
t=5672 A0 gather critical=power(14%) energy=99
t=5693 A1 gather critical=power(14%) energy=99
t=5755 A0 gather critical=power(14%) energy=99
t=5773 A1 gather critical=power(13%) energy=99
t=6065 A0 noop critical=power(12%) energy=90
t=6066 A0 process critical=power(12%) energy=90
t=6117 A1 noop critical=power(11%) energy=93
t=6178 A0 deposit critical=power(11%) energy=100
t=6179 A1 process critical=power(14%) energy=100
t=6206 A0 process critical=power(14%) energy=100
t=6220 A1 deposit critical=power(14%) energy=100
t=6241 A1 process critical=power(17%) energy=100
t=6283 A0 deposit critical=power(16%) energy=100
t=6322 A1 deposit critical=power(19%) energy=100
t=6377 A0 process critical=thermal(19%) energy=100
t=6399 A1 process critical=thermal(19%) energy=100
t=6435 A0 deposit critical=thermal(19%) energy=100
t=6486 A1 deposit critical=thermal(19%) energy=100
t=6532 A0 process critical=thermal(19%) energy=100
t=6559 A1 process critical=thermal(18%) energy=100
t=6609 A0 deposit critical=thermal(18%) energy=100
t=6626 A1 deposit critical=thermal(18%) energy=100
t=6893 A0 gather critical=thermal(17%) energy=100
t=6923 A1 gather critical=thermal(17%) energy=100
t=6949 A0 gather critical=thermal(17%) energy=99
t=6990 A1 gather critical=thermal(17%) energy=99
t=7008 A0 gather critical=thermal(17%) energy=98
t=7013 A1 gather critical=thermal(17%) energy=98
t=7058 A0 gather critical=thermal(17%) energy=97
t=7084 A1 gather critical=thermal(16%) energy=97
t=7357 A0 noop critical=thermal(15%) energy=94
t=7398 A1 noop critical=thermal(15%) energy=98
t=7424 A0 process critical=thermal(15%) energy=100
t=7457 A1 process critical=thermal(15%) energy=100
t=7467 A0 deposit critical=thermal(15%) energy=100
t=7507 A0 process critical=thermal(17%) energy=100
t=7526 A1 deposit critical=thermal(17%) energy=100
t=7551 A1 process critical=thermal(18%) energy=100
t=7594 A0 deposit critical=thermal(18%) energy=100
t=7641 A1 deposit critical=thermal(18%) energy=100
t=7657 A0 process critical=thermal(19%) energy=100
t=7721 A1 process critical=thermal(19%) energy=100
t=7744 A0 deposit critical=thermal(19%) energy=100
t=7789 A0 process critical=thermal(20%) energy=100
t=7836 A1 deposit critical=thermal(20%) energy=100
t=7872 A0 deposit critical=thermal(20%) energy=100
t=7907 A1 process critical=thermal(21%) energy=100
t=8014 A1 deposit critical=thermal(21%) energy=100
t=8162 A0 gather critical=thermal(21%) energy=100
t=8179 A0 gather critical=thermal(21%) energy=99
t=8201 A0 gather critical=thermal(21%) energy=98
t=8228 A1 gather critical=thermal(21%) energy=100
t=8271 A0 gather critical=thermal(21%) energy=97
t=8309 A1 gather critical=thermal(21%) energy=99
t=8376 A1 gather critical=thermal(21%) energy=98
t=8424 A1 gather critical=thermal(20%) energy=97
t=8568 A0 noop critical=thermal(20%) energy=93
t=8598 A0 process critical=thermal(20%) energy=97
t=8653 A1 noop critical=thermal(20%) energy=92
t=8710 A0 deposit critical=thermal(19%) energy=100
t=8764 A1 process critical=power(19%) energy=100
t=8807 A0 process critical=power(19%) energy=100
t=8842 A1 deposit critical=power(19%) energy=100
t=8891 A0 deposit critical=power(18%) energy=100
t=8922 A1 process critical=power(18%) energy=100
t=8961 A0 process critical=power(18%) energy=100
t=8999 A1 deposit critical=power(18%) energy=100
t=9032 A0 deposit critical=power(17%) energy=100
t=9090 A1 process critical=power(17%) energy=100
t=9150 A0 process critical=power(17%) energy=100
t=9203 A1 deposit critical=power(16%) energy=100
t=9204 A0 deposit critical=power(16%) energy=100
t=9265 A1 process critical=power(16%) energy=100
t=9333 A1 deposit critical=power(16%) energy=100
t=9512 A0 gather critical=power(15%) energy=100
t=9546 A0 gather critical=power(14%) energy=100
t=9579 A1 gather critical=power(14%) energy=100
t=9624 A0 gather critical=power(14%) energy=99
t=9655 A1 gather critical=power(14%) energy=100
t=9673 A0 gather critical=power(14%) energy=99
t=9695 A1 gather critical=power(13%) energy=99
t=9762 A1 gather critical=power(13%) energy=99
t=10002 A0 noop critical=power(11%) energy=98
t=10054 A0 process critical=power(11%) energy=100
t=10083 A1 noop critical=power(11%) energy=94
t=10106 A1 process critical=power(11%) energy=98
t=10116 A0 deposit critical=power(11%) energy=100
t=10147 A0 process critical=power(14%) energy=100
t=10199 A1 deposit critical=power(13%) energy=100
t=10227 A0 deposit critical=power(16%) energy=100
t=10270 A1 process critical=biofilter(18%) energy=100
t=10313 A0 process critical=biofilter(18%) energy=100
t=10351 A1 deposit critical=biofilter(18%) energy=100
t=10400 A0 deposit critical=biofilter(18%) energy=100
t=10430 A1 process critical=biofilter(18%) energy=100
t=10449 A0 process critical=biofilter(18%) energy=100
t=10462 A1 deposit critical=biofilter(18%) energy=100
t=10509 A1 process critical=biofilter(18%) energy=100
t=10535 A0 deposit critical=biofilter(18%) energy=100
t=10607 A1 deposit critical=biofilter(18%) energy=100
t=10837 A0 gather critical=biofilter(17%) energy=100
t=10859 A0 gather critical=biofilter(17%) energy=99
t=10891 A0 gather critical=biofilter(17%) energy=99
t=10926 A1 gather critical=biofilter(17%) energy=100
t=10958 A0 gather critical=biofilter(17%) energy=98
t=10996 A1 gather critical=biofilter(17%) energy=99
t=11052 A1 gather critical=biofilter(17%) energy=99
t=11104 A1 gather critical=biofilter(17%) energy=98
t=11389 A0 noop critical=biofilter(16%) energy=93
t=11415 A0 process critical=biofilter(16%) energy=97
t=11456 A0 deposit critical=biofilter(16%) energy=100
t=11485 A0 process critical=thermal(17%) energy=100
t=11525 A1 noop critical=thermal(17%) energy=95
t=11526 A0 deposit critical=thermal(17%) energy=100
t=11564 A1 process critical=thermal(17%) energy=100
t=11583 A0 process critical=thermal(17%) energy=100
t=11630 A1 deposit critical=thermal(16%) energy=100
t=11674 A0 deposit critical=thermal(16%) energy=100
t=11718 A1 process critical=thermal(16%) energy=100
t=11744 A0 process critical=thermal(16%) energy=100
t=11783 A1 deposit critical=thermal(16%) energy=100
t=11810 A0 deposit critical=thermal(16%) energy=100
t=11845 A1 process critical=thermal(16%) energy=100
t=11893 A1 deposit critical=thermal(15%) energy=100
t=11957 A1 process critical=thermal(15%) energy=100
t=12001 A1 deposit critical=thermal(15%) energy=100
t=12048 A0 gather critical=thermal(15%) energy=100
t=12086 A0 gather critical=thermal(15%) energy=99
t=12109 A0 gather critical=thermal(15%) energy=98
t=12132 A0 gather critical=thermal(15%) energy=97
t=12168 A1 gather critical=thermal(14%) energy=100
t=12204 A1 gather critical=thermal(14%) energy=99
t=12236 A1 gather critical=thermal(14%) energy=98
t=12274 A1 gather critical=thermal(14%) energy=97
t=12398 A0 noop critical=thermal(14%) energy=91
t=12440 A0 process critical=thermal(13%) energy=98
t=12478 A0 deposit critical=thermal(13%) energy=100
t=12519 A0 process critical=thermal(15%) energy=100
t=12551 A1 noop critical=thermal(15%) energy=93
t=12587 A0 deposit critical=thermal(15%) energy=100
t=12609 A1 process critical=power(15%) energy=100
t=12628 A0 process critical=power(15%) energy=100
t=12655 A1 deposit critical=power(15%) energy=100
t=12685 A1 process critical=power(15%) energy=100
t=12712 A0 deposit critical=power(15%) energy=100
t=12751 A0 process critical=power(15%) energy=100
t=12792 A1 deposit critical=power(14%) energy=100
t=12833 A0 deposit critical=power(14%) energy=100
t=12873 A1 process critical=power(14%) energy=100
t=12905 A1 deposit critical=power(14%) energy=100
t=12950 A1 process critical=power(13%) energy=100
t=12982 A1 deposit critical=power(13%) energy=100
t=13098 A0 gather critical=power(12%) energy=100
t=13120 A0 gather critical=power(12%) energy=100
t=13161 A0 gather critical=power(12%) energy=99
t=13212 A1 gather critical=power(12%) energy=100
t=13233 A0 gather critical=power(12%) energy=99
t=13267 A1 gather critical=power(11%) energy=100
t=13325 A1 gather critical=power(11%) energy=99
t=13387 A1 gather critical=power(11%) energy=99
t=13520 A0 noop critical=power(10%) energy=92
t=13554 A0 process critical=power(10%) energy=97
t=13585 A0 deposit critical=power(9%) energy=100
t=13632 A0 process critical=power(12%) energy=100
t=13687 A1 noop critical=power(12%) energy=95
t=13729 A0 deposit critical=power(12%) energy=100
t=13752 A1 process critical=power(14%) energy=100
t=13773 A0 process critical=power(14%) energy=100
t=13791 A1 deposit critical=power(14%) energy=100
t=13841 A1 process critical=power(15%) energy=100
t=13871 A0 deposit critical=power(15%) energy=100
t=13882 A1 deposit critical=power(17%) energy=100
t=13935 A0 process critical=thermal(17%) energy=100
t=13940 A1 process critical=thermal(17%) energy=100
t=13992 A0 deposit critical=thermal(17%) energy=100
t=14019 A1 deposit critical=thermal(16%) energy=100
t=14099 A1 process critical=thermal(16%) energy=100
t=14135 A1 deposit critical=thermal(16%) energy=100
t=14219 A0 gather critical=thermal(16%) energy=100
t=14246 A0 gather critical=thermal(16%) energy=99
t=14267 A0 gather critical=thermal(16%) energy=98
t=14297 A0 gather critical=thermal(15%) energy=97
t=14390 A1 gather critical=thermal(15%) energy=100
t=14444 A1 gather critical=thermal(15%) energy=99
t=14520 A1 gather critical=thermal(15%) energy=98
t=14563 A0 noop critical=thermal(14%) energy=94
t=14603 A1 gather critical=thermal(14%) energy=97
t=14614 A0 process critical=thermal(14%) energy=100
t=14709 A0 deposit critical=thermal(14%) energy=100
t=14749 A0 process critical=thermal(15%) energy=100
t=14816 A0 deposit critical=thermal(14%) energy=100
t=14818 A0 process critical=power(15%) energy=100
t=14837 A1 noop critical=power(15%) energy=90
t=14848 A1 process critical=power(15%) energy=92
t=14849 A0 deposit critical=power(15%) energy=100
t=14893 A0 process critical=power(14%) energy=100
t=14940 A1 deposit critical=power(14%) energy=100
t=14969 A0 deposit critical=power(14%) energy=100
t=15007 A1 process critical=power(14%) energy=100
t=15062 A1 deposit critical=power(13%) energy=100
t=15106 A1 process critical=power(13%) energy=100
t=15163 A1 deposit critical=power(13%) energy=100
t=15220 A1 process critical=power(12%) energy=100
t=15260 A0 gather critical=power(12%) energy=100
t=15290 A1 deposit critical=power(12%) energy=100
t=15309 A0 gather critical=power(12%) energy=100
t=15373 A0 gather critical=power(11%) energy=99
t=15414 A0 gather critical=power(11%) energy=99
t=15547 A1 gather critical=power(10%) energy=100
t=15579 A1 gather critical=power(10%) energy=100
t=15608 A1 gather critical=power(10%) energy=99
t=15641 A1 gather critical=power(10%) energy=99
t=15674 A0 noop critical=power(10%) energy=91
t=15712 A0 process critical=power(9%) energy=96
t=15763 A0 deposit critical=power(9%) energy=100
t=15815 A0 process critical=power(12%) energy=100
t=15897 A0 deposit critical=power(11%) energy=100
t=15929 A1 noop critical=power(12%) energy=97
t=15985 A0 process critical=power(12%) energy=100
t=16024 A1 process critical=power(11%) energy=100
t=16028 A0 deposit critical=power(11%) energy=100
t=16080 A0 process critical=power(12%) energy=100
t=16109 A1 deposit critical=power(12%) energy=100
t=16110 A1 process critical=power(13%) energy=100
t=16144 A0 deposit critical=power(13%) energy=100
t=16178 A1 deposit critical=power(14%) energy=100
t=16211 A1 process critical=power(14%) energy=100
t=16252 A1 deposit critical=power(14%) energy=100
t=16307 A1 process critical=power(15%) energy=100
t=16357 A1 deposit critical=power(14%) energy=100
t=16459 A0 gather critical=power(15%) energy=100
t=16480 A0 gather critical=power(15%) energy=100
t=16515 A0 gather critical=power(14%) energy=99
t=16560 A0 gather critical=power(14%) energy=99
t=16606 A1 gather critical=power(14%) energy=100
t=16652 A1 gather critical=power(14%) energy=100
t=16669 A1 gather critical=power(13%) energy=99
t=16701 A1 gather critical=power(13%) energy=99
t=16892 A0 noop critical=power(12%) energy=96
t=16929 A0 process critical=power(12%) energy=100
t=16979 A1 noop critical=power(12%) energy=93
t=17003 A0 deposit critical=power(11%) energy=100
t=17043 A1 process critical=thermal(13%) energy=100
t=17088 A0 process critical=power(13%) energy=100
t=17120 A1 deposit critical=power(13%) energy=100
t=17125 A0 deposit critical=thermal(13%) energy=100
t=17138 A1 process critical=thermal(13%) energy=100
t=17179 A0 process critical=thermal(13%) energy=100
t=17194 A1 deposit critical=thermal(13%) energy=100
t=17244 A1 process critical=thermal(12%) energy=100
t=17275 A0 deposit critical=thermal(12%) energy=100
t=17315 A1 deposit critical=thermal(12%) energy=100
t=17333 A0 process critical=thermal(12%) energy=100
t=17363 A1 process critical=thermal(12%) energy=100
t=17364 A0 deposit critical=thermal(12%) energy=100
t=17434 A1 deposit critical=thermal(12%) energy=100
t=17554 A0 gather critical=thermal(11%) energy=100
t=17597 A0 gather critical=thermal(11%) energy=99
t=17653 A1 gather critical=thermal(11%) energy=100
t=17663 A0 gather critical=thermal(11%) energy=98
t=17682 A1 gather critical=thermal(11%) energy=99
t=17735 A0 gather critical=thermal(10%) energy=97
t=17952 A1 noop critical=thermal(10%) energy=93
t=17973 A0 noop critical=thermal(10%) energy=93
