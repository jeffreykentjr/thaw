## H. HEADER
t=0-18000 unit_id=behavior-heuristic-ref-v1/heuristic_L0_k8/s3_a1 controller=heuristic condition=heuristic_L0_k8 config=level0_1x arm=k8 K=8 jitter_cv=0.0 seed=3
t=0-18000 outcome=win survival=18000/18000 realized_gap=37.38 cv=1.70 dispatches=478 log_steps=368 deposits(bin)=103
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=6784 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=33 (OBS t=2001) I=100.0
t=3600 20% T=27 P=27 B=30 (OBS t=3505) I=100.0
t=5400 30% T=23 P=39 B=27 (OBS t=5505) I=100.0
t=7200 40% T=24 P=30 B=24 (OBS t=7001) I=100.0
t=9000 50% T=41 P=18 B=28 (OBS t=9001) I=100.0
t=10800 60% T=46 P=24 B=33 (OBS t=11001) I=100.0
t=12600 70% T=40 P=22 B=38 (OBS t=12505) I=100.0
t=14400 80% T=33 P=16 B=35 (OBS t=14505) I=100.0
t=16200 90% T=27 P=13 B=32 (OBS t=16001) I=100.0
t=18000 100% T=20 P=6 B=29 (OBS t=18001) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=569 biofilter first <= 25% (controller critical= readout)
t=1513 power first <= 25% (controller critical= readout)
t=16881 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-709 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=709-1709 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1709-2469 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2469-3037 A0.C4 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=3037-3525 A0.C5 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3525-4037 A0.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=4037-4805 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4805-5293 A0.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5293-5805 A0.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5805-6317 A0.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6317-6829 A0.C11 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6829-7845 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=7845-8837 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=8837-9581 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9581-10149 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10149-11165 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=11165-11733 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11733-12325 A0.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12325-12917 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12917-13509 A0.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13509-14101 A0.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14101-14693 A0.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14693-15285 A0.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15285-15877 A0.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15877-16469 A0.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16469-17061 A0.C26 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17061-17645 A0.C27 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17645-18001 A0.C28 Z0>Z3 150t | gather x1 Z3(P) | >Z0 ?t
t=0-18000 A0 SUMMARY cycles=28 gathers/trip={1: 19, 2: 1, 4: 8} zone_lanes={'T': 12, 'B/T': 16, 'P': 25} mean_cycle=642t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 53, 'noop': 27, 'process': 52, 'deposit': 52}
t=29-725 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=725-1725 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1725-2485 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2485-3013 A1.C4 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3013-3501 A1.C5 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3501-4013 A1.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=4013-4781 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4781-5269 A1.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5269-5781 A1.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5781-6293 A1.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6293-6805 A1.C11 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6805-7317 A1.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7317-8325 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=8325-9317 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=9317-10013 A1.C15 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=10013-11013 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 26t in 1 spans
t=11013-11645 A1.C17 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=11645-12213 A1.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12213-12805 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12805-13397 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13397-13989 A1.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13989-14581 A1.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14581-15173 A1.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15173-15765 A1.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15765-16357 A1.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16357-16949 A1.C26 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16949-17541 A1.C27 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17541-18001 A1.C28 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t
t=0-18000 A1 SUMMARY cycles=28 gathers/trip={1: 19, 2: 1, 3: 1, 4: 7} zone_lanes={'T': 12, 'B/T': 16, 'P': 24} mean_cycle=642t idle=26t (0.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 52, 'noop': 28, 'process': 51, 'deposit': 51}

## E. EVENT LOG
t=0 E.1 warn: 8 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18001 E.2 end of metrics log outcome=win
t=17121-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17121 A1 gather critical=power(10%) energy=84
t=17233 A0 gather critical=power(9%) energy=84
t=17473 A1 noop critical=power(8%) energy=91
t=17481 A1 process critical=power(8%) energy=92
t=17513 A1 deposit critical=power(7%) energy=96
t=17577 A0 noop critical=power(8%) energy=90
t=17585 A0 process critical=power(8%) energy=91
t=17617 A0 deposit critical=power(8%) energy=95
t=17713 A1 gather critical=power(8%) energy=84
t=17817 A0 gather critical=power(7%) energy=83

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=46 {'gather': 13, 'noop': 7, 'process': 13, 'deposit': 13} bin_action_starts=38 | per-agent A0:24 A1:22
t=3600-5400 log_steps=42 {'gather': 12, 'noop': 6, 'process': 12, 'deposit': 12} bin_action_starts=36 | per-agent A0:21 A1:21
t=5400-7200 log_steps=29 {'gather': 11, 'noop': 6, 'process': 6, 'deposit': 6} bin_action_starts=31 | per-agent A0:16 A1:13
t=7200-9000 log_steps=42 {'noop': 4, 'process': 13, 'deposit': 13, 'gather': 12} bin_action_starts=32 | per-agent A0:22 A1:20
t=9000-10800 log_steps=44 {'gather': 16, 'noop': 4, 'process': 12, 'deposit': 12} bin_action_starts=37 | per-agent A0:21 A1:23
t=10800-12600 log_steps=39 {'noop': 6, 'process': 13, 'deposit': 13, 'gather': 7} bin_action_starts=32 | per-agent A0:18 A1:21
t=12600-14400 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=14400-16200 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=16200-18000 log_steps=24 {'noop': 6, 'process': 6, 'deposit': 6, 'gather': 6} bin_action_starts=24 | per-agent A0:12 A1:12
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 7000:1 8000:1 9000:3 10000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 4/105

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=9 A1 move_to critical=thermal(20%) energy=100
t=169 A0 gather critical=thermal(19%) energy=88
t=177 A1 gather critical=thermal(19%) energy=88
t=185 A0 gather critical=thermal(19%) energy=88
t=193 A1 gather critical=thermal(19%) energy=88
t=201 A0 gather critical=thermal(19%) energy=87
t=209 A1 gather critical=thermal(19%) energy=87
t=217 A0 gather critical=thermal(19%) energy=86
t=225 A1 gather critical=thermal(19%) energy=86
t=513 A0 noop critical=thermal(18%) energy=91
t=521 A1 noop critical=thermal(18%) energy=91
t=529 A0 process critical=thermal(18%) energy=93
t=537 A1 process critical=thermal(18%) energy=93
t=561 A0 deposit critical=thermal(18%) energy=98
t=569 A0 process critical=biofilter(19%) energy=99
t=577 A1 deposit critical=biofilter(19%) energy=99
t=585 A1 process critical=biofilter(19%) energy=100
t=601 A0 deposit critical=biofilter(19%) energy=100
t=609 A0 process critical=biofilter(19%) energy=100
t=617 A1 deposit critical=biofilter(19%) energy=100
t=625 A1 process critical=biofilter(19%) energy=100
t=641 A0 deposit critical=biofilter(19%) energy=100
t=649 A0 process critical=biofilter(19%) energy=100
t=657 A1 deposit critical=biofilter(19%) energy=100
t=665 A1 process critical=biofilter(19%) energy=100
t=681 A0 deposit critical=biofilter(19%) energy=100
t=697 A1 deposit critical=biofilter(19%) energy=100
t=961 A0 gather critical=biofilter(18%) energy=81
t=977 A1 gather critical=biofilter(18%) energy=81
t=985 A0 gather critical=biofilter(18%) energy=80
t=993 A1 gather critical=biofilter(18%) energy=80
t=1001 A0 gather critical=biofilter(18%) energy=80
t=1009 A1 gather critical=biofilter(18%) energy=80
t=1017 A0 gather critical=biofilter(18%) energy=79
t=1025 A1 gather critical=biofilter(18%) energy=79
t=1513 A0 noop critical=power(16%) energy=90
t=1521 A1 noop critical=power(16%) energy=90
t=1529 A0 process critical=power(16%) energy=92
t=1537 A1 process critical=power(16%) energy=92
t=1561 A0 deposit critical=power(15%) energy=97
t=1569 A0 process critical=power(15%) energy=98
t=1577 A1 deposit critical=power(15%) energy=98
t=1585 A1 process critical=power(15%) energy=99
t=1601 A0 deposit critical=power(15%) energy=100
t=1609 A0 process critical=power(15%) energy=100
t=1617 A1 deposit critical=power(15%) energy=100
t=1625 A1 process critical=power(15%) energy=100
t=1641 A0 deposit critical=power(15%) energy=100
t=1649 A0 process critical=power(15%) energy=100
t=1657 A1 deposit critical=power(15%) energy=100
t=1665 A1 process critical=power(15%) energy=100
t=1681 A0 deposit critical=power(15%) energy=100
t=1697 A1 deposit critical=power(15%) energy=100
t=1881 A0 gather critical=power(13%) energy=86
t=1897 A1 gather critical=power(13%) energy=86
t=1905 A0 gather critical=power(13%) energy=86
t=1913 A1 gather critical=power(13%) energy=86
t=1921 A0 gather critical=power(13%) energy=86
t=1929 A1 gather critical=power(13%) energy=86
t=1937 A0 gather critical=power(13%) energy=85
t=1945 A1 gather critical=power(13%) energy=85
t=2273 A0 noop critical=power(11%) energy=90
t=2281 A1 noop critical=power(11%) energy=90
t=2289 A0 process critical=power(11%) energy=93
t=2297 A1 process critical=power(11%) energy=93
t=2321 A0 deposit critical=power(11%) energy=97
t=2329 A0 process critical=power(14%) energy=98
t=2337 A1 deposit critical=power(14%) energy=98
t=2345 A1 process critical=power(17%) energy=99
t=2361 A0 deposit critical=power(16%) energy=100
t=2369 A0 process critical=power(19%) energy=100
t=2377 A1 deposit critical=power(19%) energy=100
t=2385 A1 process critical=power(22%) energy=100
t=2401 A0 deposit critical=power(22%) energy=100
t=2409 A0 process critical=thermal(25%) energy=100
t=2417 A1 deposit critical=thermal(25%) energy=100
t=2425 A1 process critical=thermal(25%) energy=100
t=2441 A0 deposit critical=thermal(25%) energy=100
t=2457 A1 deposit critical=thermal(25%) energy=100
t=2617 A0 gather critical=thermal(24%) energy=88
t=2633 A1 noop critical=thermal(24%) energy=88
t=2641 A0 gather critical=thermal(24%) energy=88
t=2649 A1 gather critical=thermal(24%) energy=88
t=2921 A0 noop critical=thermal(23%) energy=90
t=2929 A1 noop critical=thermal(23%) energy=91
t=2937 A0 process critical=thermal(23%) energy=93
t=2945 A1 process critical=thermal(23%) energy=94
t=2969 A0 deposit critical=thermal(23%) energy=97
t=2977 A0 process critical=thermal(25%) energy=98
t=2985 A1 deposit critical=thermal(25%) energy=99
t=3009 A0 deposit critical=thermal(26%) energy=100
t=3161 A1 gather critical=thermal(26%) energy=88
t=3185 A0 gather critical=thermal(26%) energy=88
t=3433 A1 noop critical=thermal(25%) energy=90
t=3441 A1 process critical=thermal(25%) energy=91
t=3457 A0 noop critical=thermal(25%) energy=90
t=3465 A0 process critical=thermal(25%) energy=91
t=3473 A1 deposit critical=thermal(25%) energy=95
t=3497 A0 deposit critical=thermal(26%) energy=95
t=3649 A1 gather critical=thermal(26%) energy=85
t=3673 A0 gather critical=thermal(26%) energy=85
t=3945 A1 noop critical=power(25%) energy=90
t=3953 A1 process critical=power(25%) energy=91
t=3969 A0 noop critical=power(25%) energy=90
t=3977 A0 process critical=power(25%) energy=91
t=3985 A1 deposit critical=power(24%) energy=96
t=4009 A0 deposit critical=power(24%) energy=96
t=4185 A1 gather critical=power(23%) energy=83
t=4201 A1 gather critical=power(23%) energy=83
t=4209 A0 gather critical=power(23%) energy=83
t=4217 A1 gather critical=power(23%) energy=82
t=4225 A0 gather critical=power(23%) energy=83
t=4233 A1 gather critical=power(23%) energy=82
t=4241 A0 gather critical=power(23%) energy=82
t=4257 A0 gather critical=power(23%) energy=82
t=4593 A1 noop critical=power(21%) energy=91
t=4601 A1 process critical=power(21%) energy=92
t=4617 A0 noop critical=power(21%) energy=91
t=4625 A0 process critical=power(21%) energy=92
t=4633 A1 deposit critical=power(21%) energy=96
t=4641 A1 process critical=power(23%) energy=97
t=4657 A0 deposit critical=power(23%) energy=96
t=4665 A0 process critical=thermal(25%) energy=97
t=4673 A1 deposit critical=thermal(24%) energy=100
t=4681 A1 process critical=thermal(24%) energy=100
t=4697 A0 deposit critical=thermal(24%) energy=100
t=4705 A0 process critical=thermal(24%) energy=100
t=4713 A1 deposit critical=thermal(24%) energy=100
t=4721 A1 process critical=thermal(24%) energy=100
t=4737 A0 deposit critical=thermal(24%) energy=100
t=4745 A0 process critical=thermal(24%) energy=100
t=4753 A1 deposit critical=thermal(24%) energy=100
t=4777 A0 deposit critical=thermal(24%) energy=100
t=4929 A1 gather critical=thermal(24%) energy=88
t=4953 A0 gather critical=thermal(23%) energy=88
t=5201 A1 noop critical=thermal(22%) energy=90
t=5209 A1 process critical=thermal(22%) energy=91
t=5225 A0 noop critical=thermal(22%) energy=90
t=5233 A0 process critical=thermal(22%) energy=91
t=5241 A1 deposit critical=thermal(22%) energy=95
t=5265 A0 deposit critical=thermal(23%) energy=95
t=5417 A1 gather critical=thermal(24%) energy=85
t=5441 A0 gather critical=thermal(24%) energy=85
t=5713 A1 noop critical=thermal(23%) energy=90
t=5721 A1 process critical=thermal(23%) energy=91
t=5737 A0 noop critical=thermal(22%) energy=90
t=5745 A0 process critical=thermal(22%) energy=91
t=5753 A1 deposit critical=thermal(22%) energy=96
t=5777 A0 deposit critical=thermal(23%) energy=96
t=5929 A1 gather critical=thermal(24%) energy=85
t=5953 A0 gather critical=thermal(24%) energy=85
t=6225 A1 noop critical=thermal(23%) energy=90
t=6233 A1 process critical=thermal(23%) energy=92
t=6249 A0 noop critical=thermal(23%) energy=90
t=6257 A0 process critical=thermal(23%) energy=92
t=6265 A1 deposit critical=thermal(23%) energy=96
t=6289 A0 deposit critical=thermal(23%) energy=96
t=6441 A1 gather critical=thermal(24%) energy=85
t=6465 A0 gather critical=thermal(24%) energy=85
t=6737 A1 noop critical=thermal(23%) energy=91
t=6745 A1 process critical=thermal(23%) energy=92
t=6761 A0 noop critical=thermal(23%) energy=91
t=6769 A0 process critical=thermal(23%) energy=92
t=6777 A1 deposit critical=thermal(23%) energy=96
t=6801 A0 deposit critical=thermal(23%) energy=96
t=6953 A1 gather critical=thermal(24%) energy=85
t=7081 A0 gather critical=thermal(23%) energy=78
t=7097 A0 gather critical=thermal(23%) energy=77
t=7113 A0 gather critical=thermal(23%) energy=76
t=7129 A0 gather critical=thermal(23%) energy=76
t=7249 A1 noop critical=thermal(23%) energy=91
t=7257 A1 process critical=thermal(23%) energy=92
t=7289 A1 deposit critical=thermal(23%) energy=96
t=7569 A1 gather critical=thermal(23%) energy=78
t=7585 A1 gather critical=thermal(23%) energy=77
t=7601 A1 gather critical=thermal(22%) energy=76
t=7617 A1 gather critical=thermal(22%) energy=76
t=7657 A0 noop critical=thermal(22%) energy=91
t=7665 A0 process critical=thermal(22%) energy=92
t=7697 A0 deposit critical=thermal(22%) energy=96
t=7705 A0 process critical=biofilter(23%) energy=98
t=7737 A0 deposit critical=biofilter(23%) energy=100
t=7745 A0 process critical=biofilter(23%) energy=100
t=7777 A0 deposit critical=biofilter(23%) energy=100
t=7785 A0 process critical=biofilter(23%) energy=100
t=7817 A0 deposit critical=biofilter(23%) energy=100
t=8097 A0 gather critical=biofilter(22%) energy=81
t=8113 A0 gather critical=biofilter(22%) energy=80
t=8129 A0 gather critical=biofilter(22%) energy=80
t=8137 A1 noop critical=biofilter(22%) energy=90
t=8145 A1 process critical=biofilter(22%) energy=91
t=8153 A0 gather critical=biofilter(22%) energy=79
t=8177 A1 deposit critical=biofilter(22%) energy=95
t=8185 A1 process critical=biofilter(22%) energy=97
t=8217 A1 deposit critical=biofilter(22%) energy=100
t=8225 A1 process critical=biofilter(22%) energy=100
t=8257 A1 deposit critical=biofilter(22%) energy=100
t=8265 A1 process critical=biofilter(22%) energy=100
t=8297 A1 deposit critical=biofilter(22%) energy=100
t=8577 A1 gather critical=power(20%) energy=81
t=8593 A1 gather critical=power(20%) energy=80
t=8609 A1 gather critical=power(20%) energy=79
t=8625 A1 gather critical=power(20%) energy=79
t=8649 A0 noop critical=power(20%) energy=90
t=8657 A0 process critical=power(20%) energy=91
t=8689 A0 deposit critical=power(20%) energy=95
t=8697 A0 process critical=power(20%) energy=97
t=8729 A0 deposit critical=power(19%) energy=100
t=8737 A0 process critical=power(19%) energy=100
t=8769 A0 deposit critical=power(19%) energy=100
t=8777 A0 process critical=power(19%) energy=100
t=8809 A0 deposit critical=power(19%) energy=100
t=9009 A0 gather critical=power(18%) energy=86
t=9025 A0 gather critical=power(18%) energy=86
t=9041 A0 gather critical=power(17%) energy=86
t=9057 A0 gather critical=power(17%) energy=85
t=9129 A1 noop critical=power(17%) energy=91
t=9137 A1 process critical=power(17%) energy=92
t=9169 A1 deposit critical=power(17%) energy=96
t=9177 A1 process critical=power(17%) energy=97
t=9209 A1 deposit critical=power(16%) energy=100
t=9217 A1 process critical=power(16%) energy=100
t=9249 A1 deposit critical=power(16%) energy=100
t=9257 A1 process critical=power(16%) energy=100
t=9289 A1 deposit critical=power(16%) energy=100
t=9393 A0 noop critical=power(15%) energy=90
t=9401 A0 process critical=power(15%) energy=91
t=9433 A0 deposit critical=power(15%) energy=96
t=9441 A0 process critical=power(18%) energy=97
t=9473 A0 deposit critical=power(18%) energy=100
t=9481 A0 process critical=power(21%) energy=100
t=9489 A1 gather critical=power(21%) energy=86
t=9505 A1 gather critical=power(21%) energy=86
t=9513 A0 deposit critical=power(21%) energy=100
t=9521 A0 process critical=power(23%) energy=100
t=9529 A1 gather critical=power(23%) energy=86
t=9553 A0 deposit critical=power(23%) energy=100
t=9753 A0 gather critical=power(25%) energy=86
t=9865 A1 noop critical=power(24%) energy=91
t=9873 A1 process critical=power(24%) energy=92
t=9905 A1 deposit critical=power(24%) energy=96
t=9913 A1 process critical=biofilter(27%) energy=97
t=9945 A1 deposit critical=power(27%) energy=100
t=9953 A1 process critical=biofilter(27%) energy=100
t=9985 A1 deposit critical=biofilter(27%) energy=100
t=10081 A0 noop critical=biofilter(27%) energy=90
t=10089 A0 process critical=biofilter(27%) energy=91
t=10121 A0 deposit critical=biofilter(27%) energy=95
t=10265 A1 gather critical=biofilter(26%) energy=81
t=10281 A1 gather critical=biofilter(26%) energy=80
t=10297 A1 gather critical=biofilter(26%) energy=80
t=10313 A1 gather critical=biofilter(26%) energy=79
t=10401 A0 gather critical=biofilter(26%) energy=77
t=10417 A0 gather critical=biofilter(26%) energy=77
t=10433 A0 gather critical=biofilter(26%) energy=76
t=10449 A0 gather critical=biofilter(26%) energy=76
t=10809 A1 noop critical=biofilter(25%) energy=90
t=10817 A1 process critical=biofilter(25%) energy=91
t=10849 A1 deposit critical=power(25%) energy=95
t=10857 A1 process critical=power(25%) energy=97
t=10889 A1 deposit critical=power(25%) energy=100
t=10897 A1 process critical=power(25%) energy=100
t=10929 A1 deposit critical=power(25%) energy=100
t=10937 A1 process critical=power(25%) energy=100
t=10969 A0 noop critical=power(25%) energy=90
t=10977 A1 deposit critical=power(24%) energy=100
t=10985 A0 process critical=power(24%) energy=92
t=11017 A0 deposit critical=power(24%) energy=97
t=11025 A0 process critical=power(24%) energy=98
t=11057 A0 deposit critical=power(24%) energy=100
t=11065 A0 process critical=power(24%) energy=100
t=11097 A0 deposit critical=power(24%) energy=100
t=11105 A0 process critical=power(24%) energy=100
t=11137 A0 deposit critical=power(24%) energy=100
t=11185 A1 gather critical=power(23%) energy=86
t=11201 A1 gather critical=power(23%) energy=86
t=11337 A0 gather critical=power(22%) energy=86
t=11537 A1 noop critical=power(21%) energy=91
t=11545 A1 process critical=power(21%) energy=92
t=11577 A1 deposit critical=power(21%) energy=96
t=11585 A1 process critical=power(24%) energy=97
t=11617 A1 deposit critical=power(24%) energy=100
t=11665 A0 noop critical=power(24%) energy=90
t=11673 A0 process critical=power(24%) energy=91
t=11705 A0 deposit critical=power(24%) energy=95
t=11817 A1 gather critical=power(24%) energy=86
t=11905 A0 gather critical=power(24%) energy=83
t=12145 A1 noop critical=power(22%) energy=90
t=12153 A1 process critical=power(22%) energy=91
t=12185 A1 deposit critical=power(22%) energy=95
t=12257 A0 noop critical=power(23%) energy=90
t=12265 A0 process critical=power(23%) energy=91
t=12297 A0 deposit critical=power(22%) energy=96
t=12385 A1 gather critical=power(23%) energy=83
t=12497 A0 gather critical=power(22%) energy=83
t=12737 A1 noop critical=power(21%) energy=90
t=12745 A1 process critical=power(21%) energy=91
t=12777 A1 deposit critical=power(20%) energy=96
t=12849 A0 noop critical=power(21%) energy=90
t=12857 A0 process critical=power(21%) energy=91
t=12889 A0 deposit critical=power(21%) energy=96
t=12977 A1 gather critical=power(21%) energy=83
t=13089 A0 gather critical=power(21%) energy=83
t=13329 A1 noop critical=power(19%) energy=90
t=13337 A1 process critical=power(19%) energy=91
t=13369 A1 deposit critical=power(19%) energy=96
t=13441 A0 noop critical=power(19%) energy=90
t=13449 A0 process critical=power(19%) energy=92
t=13481 A0 deposit critical=power(19%) energy=96
t=13569 A1 gather critical=power(20%) energy=83
t=13681 A0 gather critical=power(19%) energy=83
t=13921 A1 noop critical=power(17%) energy=90
t=13929 A1 process critical=power(17%) energy=92
t=13961 A1 deposit critical=power(17%) energy=96
t=14033 A0 noop critical=power(18%) energy=91
t=14041 A0 process critical=power(18%) energy=92
t=14073 A0 deposit critical=power(17%) energy=96
t=14161 A1 gather critical=power(18%) energy=83
t=14273 A0 gather critical=power(17%) energy=83
t=14513 A1 noop critical=power(16%) energy=91
t=14521 A1 process critical=power(16%) energy=92
t=14553 A1 deposit critical=power(16%) energy=96
t=14625 A0 noop critical=power(16%) energy=91
t=14633 A0 process critical=power(16%) energy=92
t=14665 A0 deposit critical=power(16%) energy=96
t=14753 A1 gather critical=power(16%) energy=83
t=14865 A0 gather critical=power(16%) energy=83
t=15105 A1 noop critical=power(14%) energy=91
t=15113 A1 process critical=power(14%) energy=92
t=15145 A1 deposit critical=power(14%) energy=96
t=15217 A0 noop critical=power(14%) energy=91
t=15225 A0 process critical=power(14%) energy=92
t=15257 A0 deposit critical=power(14%) energy=96
t=15345 A1 gather critical=power(15%) energy=83
t=15457 A0 gather critical=power(14%) energy=84
t=15697 A1 noop critical=power(12%) energy=91
t=15705 A1 process critical=power(12%) energy=92
t=15737 A1 deposit critical=power(12%) energy=96
t=15809 A0 noop critical=power(13%) energy=91
t=15817 A0 process critical=power(13%) energy=92
t=15849 A0 deposit critical=power(13%) energy=96
t=15937 A1 gather critical=power(13%) energy=84
t=16049 A0 gather critical=power(12%) energy=84
t=16289 A1 noop critical=power(11%) energy=91
t=16297 A1 process critical=power(11%) energy=92
t=16329 A1 deposit critical=power(11%) energy=96
t=16401 A0 noop critical=power(11%) energy=91
t=16409 A0 process critical=power(11%) energy=92
t=16441 A0 deposit critical=power(11%) energy=96
t=16529 A1 gather critical=power(11%) energy=84
t=16641 A0 gather critical=power(11%) energy=84
t=16881 A1 noop critical=power(9%) energy=91
t=16889 A1 process critical=power(9%) energy=92
t=16921 A1 deposit critical=power(9%) energy=96
t=16993 A0 noop critical=power(10%) energy=91
t=17001 A0 process critical=power(9%) energy=92
t=17033 A0 deposit critical=power(9%) energy=96
t=17121 A1 gather critical=power(10%) energy=84
t=17233 A0 gather critical=power(9%) energy=84
t=17473 A1 noop critical=power(8%) energy=91
t=17481 A1 process critical=power(8%) energy=92
t=17513 A1 deposit critical=power(7%) energy=96
t=17577 A0 noop critical=power(8%) energy=90
t=17585 A0 process critical=power(8%) energy=91
t=17617 A0 deposit critical=power(8%) energy=95
t=17713 A1 gather critical=power(8%) energy=84
t=17817 A0 gather critical=power(7%) energy=83
