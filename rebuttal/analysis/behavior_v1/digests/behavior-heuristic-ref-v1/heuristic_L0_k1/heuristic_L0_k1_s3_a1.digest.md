## H. HEADER
t=0-18000 unit_id=behavior-heuristic-ref-v1/heuristic_L0_k1/s3_a1 controller=heuristic condition=heuristic_L0_k1 config=level0_1x arm=k1 K=None jitter_cv=0.0 seed=3
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=363 deposits(bin)=100
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=6812 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=13 B=33 (OBS t=2000) I=100.0
t=3600 20% T=26 P=27 B=30 (OBS t=3500) I=100.0
t=5400 30% T=22 P=39 B=27 (OBS t=5502) I=100.0
t=7200 40% T=23 P=30 B=24 (OBS t=7002) I=100.0
t=9000 50% T=35 P=33 B=24 (OBS t=9000) I=100.0
t=10800 60% T=28 P=27 B=37 (OBS t=11000) I=100.0
t=12600 70% T=26 P=21 B=34 (OBS t=12509) I=100.0
t=14400 80% T=19 P=20 B=31 (OBS t=14500) I=100.0
t=16200 90% T=16 P=14 B=28 (OBS t=16011) I=100.0
t=18000 100% T=11 P=9 B=25 (OBS t=18000) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=564 biofilter first <= 25% (controller critical= readout)
t=1485 power first <= 25% (controller critical= readout)
t=17744 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-684 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=684-1661 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1661-2396 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2396-2888 A0.C4 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=2888-3392 A0.C5 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3392-3896 A0.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3896-4643 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4643-5135 A0.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5135-5639 A0.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5639-6143 A0.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6143-6647 A0.C11 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6647-7151 A0.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7151-8140 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=8140-8826 A0.C14 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=8826-9803 A0.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=9803-10405 A0.C16 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=10405-10981 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10981-11557 A0.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11557-12086 A0.C19 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=12086-12669 A0.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12669-13258 A0.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13258-13848 A0.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13848-14439 A0.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14439-14945 A0.C24 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=14945-15533 A0.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15533-16123 A0.C26 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16123-16697 A0.C27 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16697-17287 A0.C28 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17287-17808 A0.C29 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=17808-18000 A0.C30 Z0>Z3 150t | gather x1 Z3(P)
t=0-18000 A0 SUMMARY cycles=30 gathers/trip={1: 22, 2: 1, 3: 1, 4: 6} zone_lanes={'T': 15, 'B/T': 12, 'P': 24} mean_cycle=599t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 51, 'noop': 29, 'process': 50, 'deposit': 50}
t=22-685 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=685-1662 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1662-2397 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2397-2889 A1.C4 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=2889-3393 A1.C5 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3393-3897 A1.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3897-4644 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4644-5136 A1.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5136-5640 A1.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5640-6144 A1.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6144-6648 A1.C11 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6648-7152 A1.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7152-8141 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=8141-8827 A1.C14 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=8827-9804 A1.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=9804-10369 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10369-10980 A1.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10980-11555 A1.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11555-12119 A1.C19 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=12119-12672 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12672-13262 A1.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13262-13853 A1.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13853-14443 A1.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14443-14947 A1.C24 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=14947-15537 A1.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15537-16127 A1.C26 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16127-16660 A1.C27 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=16660-17246 A1.C28 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17246-17812 A1.C29 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17812-18000 A1.C30 Z0>Z3 150t | gather x1 Z3(P)
t=0-18000 A1 SUMMARY cycles=30 gathers/trip={1: 22, 2: 1, 3: 1, 4: 6} zone_lanes={'T': 16, 'B/T': 12, 'P': 23} mean_cycle=599t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 2, 'gather': 51, 'noop': 29, 'process': 50, 'deposit': 50}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17428-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17428 A0 gather critical=thermal(12%) energy=83
t=17744 A0 noop critical=power(10%) energy=91
t=17756 A0 process critical=power(10%) energy=93
t=17759 A1 noop critical=power(10%) energy=90
t=17760 A1 process critical=power(10%) energy=90
t=17787 A0 deposit critical=power(10%) energy=97
t=17791 A1 deposit critical=power(10%) energy=94
t=17979 A0 gather critical=power(9%) energy=83
t=17983 A1 gather critical=power(9%) energy=81
t=17999 A1 move_to critical=power(9%) energy=80

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=44 {'gather': 14, 'noop': 6, 'process': 12, 'deposit': 12} bin_action_starts=40 | per-agent A0:22 A1:22
t=3600-5400 log_steps=42 {'noop': 6, 'process': 12, 'deposit': 12, 'gather': 12} bin_action_starts=36 | per-agent A0:21 A1:21
t=5400-7200 log_steps=30 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 6} bin_action_starts=28 | per-agent A0:15 A1:15
t=7200-9000 log_steps=46 {'gather': 14, 'noop': 4, 'process': 14, 'deposit': 14} bin_action_starts=36 | per-agent A0:23 A1:23
t=9000-10800 log_steps=39 {'gather': 13, 'noop': 4, 'process': 11, 'deposit': 11} bin_action_starts=34 | per-agent A0:21 A1:18
t=10800-12600 log_steps=27 {'noop': 6, 'process': 7, 'deposit': 7, 'gather': 7} bin_action_starts=26 | per-agent A0:12 A1:15
t=12600-14400 log_steps=28 {'noop': 8, 'process': 8, 'deposit': 6, 'gather': 6} bin_action_starts=26 | per-agent A0:14 A1:14
t=14400-16200 log_steps=26 {'deposit': 8, 'gather': 6, 'noop': 6, 'process': 6} bin_action_starts=26 | per-agent A0:13 A1:13
t=16200-18000 log_steps=27 {'gather': 8, 'noop': 6, 'process': 6, 'deposit': 6, 'move_to': 1} bin_action_starts=27 | per-agent A0:13 A1:14
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 7000:2 8000:3 9000:1 11000:1 12000:1 14000:2 17000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 2/102

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=2 A1 move_to critical=thermal(20%) energy=100
t=162 A0 gather critical=thermal(19%) energy=88
t=163 A1 gather critical=thermal(19%) energy=88
t=178 A0 gather critical=thermal(19%) energy=88
t=179 A1 gather critical=thermal(19%) energy=88
t=194 A0 gather critical=thermal(19%) energy=87
t=195 A1 gather critical=thermal(19%) energy=87
t=210 A0 gather critical=thermal(19%) energy=86
t=211 A1 gather critical=thermal(19%) energy=86
t=508 A0 noop critical=thermal(18%) energy=91
t=520 A1 noop critical=thermal(18%) energy=93
t=532 A0 process critical=thermal(18%) energy=95
t=533 A1 process critical=thermal(18%) energy=95
t=563 A0 deposit critical=thermal(18%) energy=99
t=564 A1 deposit critical=biofilter(19%) energy=99
t=565 A0 process critical=biofilter(19%) energy=99
t=566 A1 process critical=biofilter(19%) energy=99
t=596 A0 deposit critical=biofilter(19%) energy=100
t=597 A1 deposit critical=biofilter(19%) energy=100
t=598 A0 process critical=biofilter(19%) energy=100
t=599 A1 process critical=biofilter(19%) energy=100
t=629 A0 deposit critical=biofilter(19%) energy=100
t=630 A1 deposit critical=biofilter(19%) energy=100
t=631 A0 process critical=biofilter(19%) energy=100
t=632 A1 process critical=biofilter(19%) energy=100
t=662 A0 deposit critical=biofilter(19%) energy=100
t=663 A1 deposit critical=biofilter(19%) energy=100
t=934 A0 gather critical=biofilter(18%) energy=81
t=935 A1 gather critical=biofilter(18%) energy=81
t=950 A0 gather critical=biofilter(18%) energy=80
t=951 A1 gather critical=biofilter(18%) energy=80
t=966 A0 gather critical=biofilter(18%) energy=80
t=967 A1 gather critical=biofilter(18%) energy=80
t=982 A0 gather critical=biofilter(18%) energy=79
t=983 A1 gather critical=biofilter(18%) energy=79
t=1485 A0 noop critical=power(16%) energy=91
t=1497 A1 noop critical=power(16%) energy=93
t=1509 A0 process critical=power(16%) energy=95
t=1510 A1 process critical=power(16%) energy=95
t=1540 A0 deposit critical=power(16%) energy=99
t=1541 A1 deposit critical=power(16%) energy=99
t=1542 A0 process critical=power(16%) energy=99
t=1543 A1 process critical=power(16%) energy=99
t=1573 A0 deposit critical=power(15%) energy=100
t=1574 A1 deposit critical=power(15%) energy=100
t=1575 A0 process critical=power(15%) energy=100
t=1576 A1 process critical=power(15%) energy=100
t=1606 A0 deposit critical=power(15%) energy=100
t=1607 A1 deposit critical=power(15%) energy=100
t=1608 A0 process critical=power(15%) energy=100
t=1609 A1 process critical=power(15%) energy=100
t=1639 A0 deposit critical=power(15%) energy=100
t=1640 A1 deposit critical=power(15%) energy=100
t=1832 A0 gather critical=power(14%) energy=86
t=1833 A1 gather critical=power(14%) energy=86
t=1848 A0 gather critical=power(14%) energy=86
t=1849 A1 gather critical=power(14%) energy=86
t=1864 A0 gather critical=power(14%) energy=86
t=1865 A1 gather critical=power(14%) energy=86
t=1880 A0 gather critical=power(13%) energy=85
t=1881 A1 gather critical=power(13%) energy=85
t=2220 A0 noop critical=power(11%) energy=91
t=2232 A1 noop critical=power(11%) energy=92
t=2244 A0 process critical=power(11%) energy=94
t=2245 A1 process critical=power(11%) energy=94
t=2275 A0 deposit critical=power(11%) energy=98
t=2276 A1 deposit critical=power(14%) energy=98
t=2277 A0 process critical=power(17%) energy=99
t=2278 A1 process critical=power(17%) energy=99
t=2308 A0 deposit critical=power(17%) energy=100
t=2309 A1 deposit critical=power(20%) energy=100
t=2310 A0 process critical=power(23%) energy=100
t=2311 A1 process critical=power(23%) energy=100
t=2341 A0 deposit critical=power(23%) energy=100
t=2342 A1 deposit critical=thermal(25%) energy=100
t=2343 A0 process critical=thermal(25%) energy=100
t=2344 A1 process critical=thermal(25%) energy=100
t=2374 A0 deposit critical=thermal(25%) energy=100
t=2375 A1 deposit critical=thermal(25%) energy=100
t=2537 A0 gather critical=thermal(24%) energy=88
t=2538 A1 gather critical=thermal(24%) energy=88
t=2811 A0 noop critical=thermal(23%) energy=90
t=2823 A1 noop critical=thermal(23%) energy=92
t=2835 A0 process critical=thermal(23%) energy=94
t=2836 A1 process critical=thermal(23%) energy=94
t=2866 A0 deposit critical=thermal(23%) energy=98
t=2867 A1 deposit critical=thermal(25%) energy=98
t=3029 A0 gather critical=thermal(26%) energy=87
t=3030 A1 gather critical=thermal(26%) energy=87
t=3315 A0 noop critical=thermal(25%) energy=90
t=3327 A1 noop critical=thermal(25%) energy=92
t=3339 A0 process critical=thermal(24%) energy=94
t=3340 A1 process critical=thermal(24%) energy=94
t=3370 A0 deposit critical=thermal(24%) energy=98
t=3371 A1 deposit critical=thermal(25%) energy=98
t=3533 A0 gather critical=thermal(26%) energy=87
t=3534 A1 gather critical=thermal(26%) energy=87
t=3819 A0 noop critical=thermal(25%) energy=90
t=3831 A1 noop critical=thermal(25%) energy=92
t=3843 A0 process critical=thermal(25%) energy=94
t=3844 A1 process critical=thermal(25%) energy=94
t=3874 A0 deposit critical=thermal(24%) energy=98
t=3875 A1 deposit critical=power(25%) energy=98
t=4067 A0 gather critical=power(24%) energy=84
t=4068 A1 gather critical=power(24%) energy=84
t=4083 A0 gather critical=power(24%) energy=84
t=4084 A1 gather critical=power(24%) energy=84
t=4099 A0 gather critical=power(24%) energy=84
t=4100 A1 gather critical=power(24%) energy=84
t=4115 A0 gather critical=power(24%) energy=83
t=4116 A1 gather critical=power(24%) energy=83
t=4467 A0 noop critical=power(22%) energy=91
t=4479 A1 noop critical=power(21%) energy=92
t=4491 A0 process critical=power(21%) energy=94
t=4492 A1 process critical=power(21%) energy=94
t=4522 A0 deposit critical=power(21%) energy=98
t=4523 A1 deposit critical=thermal(24%) energy=98
t=4524 A0 process critical=thermal(24%) energy=99
t=4525 A1 process critical=thermal(24%) energy=99
t=4555 A0 deposit critical=thermal(24%) energy=100
t=4556 A1 deposit critical=thermal(24%) energy=100
t=4557 A0 process critical=thermal(24%) energy=100
t=4558 A1 process critical=thermal(24%) energy=100
t=4588 A0 deposit critical=thermal(24%) energy=100
t=4589 A1 deposit critical=thermal(24%) energy=100
t=4590 A0 process critical=thermal(24%) energy=100
t=4591 A1 process critical=thermal(24%) energy=100
t=4621 A0 deposit critical=thermal(24%) energy=100
t=4622 A1 deposit critical=thermal(24%) energy=100
t=4784 A0 gather critical=thermal(23%) energy=88
t=4785 A1 gather critical=thermal(23%) energy=88
t=5058 A0 noop critical=thermal(22%) energy=90
t=5070 A1 noop critical=thermal(22%) energy=92
t=5082 A0 process critical=thermal(22%) energy=94
t=5083 A1 process critical=thermal(22%) energy=94
t=5113 A0 deposit critical=thermal(22%) energy=98
t=5114 A1 deposit critical=thermal(23%) energy=98
t=5276 A0 gather critical=thermal(23%) energy=87
t=5277 A1 gather critical=thermal(23%) energy=87
t=5562 A0 noop critical=thermal(22%) energy=90
t=5574 A1 noop critical=thermal(22%) energy=92
t=5586 A0 process critical=thermal(22%) energy=94
t=5587 A1 process critical=thermal(22%) energy=94
t=5617 A0 deposit critical=thermal(22%) energy=98
t=5618 A1 deposit critical=thermal(23%) energy=98
t=5780 A0 gather critical=thermal(23%) energy=87
t=5781 A1 gather critical=thermal(23%) energy=87
t=6066 A0 noop critical=thermal(22%) energy=90
t=6078 A1 noop critical=thermal(22%) energy=92
t=6090 A0 process critical=thermal(22%) energy=94
t=6091 A1 process critical=thermal(22%) energy=94
t=6121 A0 deposit critical=thermal(22%) energy=98
t=6122 A1 deposit critical=thermal(23%) energy=98
t=6284 A0 gather critical=thermal(23%) energy=87
t=6285 A1 gather critical=thermal(23%) energy=87
t=6570 A0 noop critical=thermal(22%) energy=90
t=6582 A1 noop critical=thermal(22%) energy=92
t=6594 A0 process critical=thermal(22%) energy=94
t=6595 A1 process critical=thermal(22%) energy=94
t=6625 A0 deposit critical=thermal(22%) energy=98
t=6626 A1 deposit critical=thermal(23%) energy=98
t=6788 A0 gather critical=thermal(24%) energy=87
t=6789 A1 gather critical=thermal(24%) energy=87
t=7074 A0 noop critical=thermal(22%) energy=90
t=7086 A1 noop critical=thermal(22%) energy=92
t=7098 A0 process critical=thermal(22%) energy=94
t=7099 A1 process critical=thermal(22%) energy=94
t=7129 A0 deposit critical=thermal(22%) energy=98
t=7130 A1 deposit critical=thermal(23%) energy=98
t=7401 A0 gather critical=biofilter(23%) energy=79
t=7402 A1 gather critical=biofilter(23%) energy=79
t=7417 A0 gather critical=thermal(23%) energy=78
t=7418 A1 gather critical=thermal(23%) energy=78
t=7433 A0 gather critical=thermal(23%) energy=78
t=7434 A1 gather critical=thermal(23%) energy=78
t=7449 A0 gather critical=thermal(23%) energy=77
t=7450 A1 gather critical=thermal(23%) energy=77
t=7964 A0 noop critical=thermal(21%) energy=90
t=7976 A1 noop critical=thermal(21%) energy=92
t=7988 A0 process critical=thermal(21%) energy=94
t=7989 A1 process critical=thermal(21%) energy=94
t=8019 A0 deposit critical=thermal(21%) energy=98
t=8020 A1 deposit critical=biofilter(22%) energy=98
t=8021 A0 process critical=biofilter(22%) energy=98
t=8022 A1 process critical=biofilter(22%) energy=98
t=8052 A0 deposit critical=biofilter(22%) energy=100
t=8053 A1 deposit critical=power(23%) energy=100
t=8054 A0 process critical=power(23%) energy=100
t=8055 A1 process critical=power(23%) energy=100
t=8085 A0 deposit critical=power(23%) energy=100
t=8086 A1 deposit critical=power(23%) energy=100
t=8087 A0 process critical=power(23%) energy=100
t=8088 A1 process critical=power(23%) energy=100
t=8118 A0 deposit critical=power(23%) energy=100
t=8119 A1 deposit critical=power(23%) energy=100
t=8311 A0 gather critical=power(22%) energy=86
t=8312 A1 gather critical=power(22%) energy=86
t=8327 A0 gather critical=power(22%) energy=86
t=8328 A1 gather critical=power(22%) energy=86
t=8343 A0 gather critical=power(22%) energy=86
t=8344 A1 gather critical=power(22%) energy=86
t=8683 A0 noop critical=power(20%) energy=91
t=8695 A1 noop critical=power(20%) energy=93
t=8707 A0 process critical=power(19%) energy=95
t=8708 A1 process critical=power(19%) energy=95
t=8738 A0 deposit critical=power(19%) energy=99
t=8739 A1 deposit critical=power(22%) energy=99
t=8740 A0 process critical=biofilter(25%) energy=99
t=8741 A1 process critical=biofilter(25%) energy=99
t=8771 A0 deposit critical=biofilter(25%) energy=100
t=8772 A1 deposit critical=biofilter(25%) energy=100
t=8773 A0 process critical=biofilter(25%) energy=100
t=8774 A1 process critical=biofilter(25%) energy=100
t=8804 A0 deposit critical=biofilter(25%) energy=100
t=8805 A1 deposit critical=biofilter(25%) energy=100
t=9076 A0 gather critical=biofilter(24%) energy=81
t=9077 A1 gather critical=biofilter(24%) energy=81
t=9092 A0 gather critical=biofilter(24%) energy=80
t=9093 A1 gather critical=biofilter(24%) energy=80
t=9108 A0 gather critical=biofilter(24%) energy=80
t=9109 A1 gather critical=biofilter(24%) energy=80
t=9124 A0 gather critical=biofilter(24%) energy=79
t=9125 A1 gather critical=biofilter(24%) energy=79
t=9627 A0 noop critical=biofilter(23%) energy=91
t=9639 A1 noop critical=biofilter(23%) energy=93
t=9651 A0 process critical=biofilter(23%) energy=95
t=9652 A1 process critical=biofilter(23%) energy=95
t=9682 A0 deposit critical=biofilter(23%) energy=99
t=9683 A1 deposit critical=biofilter(25%) energy=99
t=9684 A0 process critical=biofilter(27%) energy=99
t=9685 A1 process critical=biofilter(27%) energy=99
t=9715 A0 deposit critical=biofilter(27%) energy=100
t=9716 A1 deposit critical=power(28%) energy=100
t=9717 A0 process critical=power(28%) energy=100
t=9718 A1 process critical=power(28%) energy=100
t=9748 A0 deposit critical=power(28%) energy=100
t=9749 A1 deposit critical=power(28%) energy=100
t=9750 A0 process critical=power(28%) energy=100
t=9751 A1 process critical=power(28%) energy=100
t=9781 A0 deposit critical=power(28%) energy=100
t=9782 A1 deposit critical=power(28%) energy=100
t=9974 A0 gather critical=power(27%) energy=86
t=9975 A1 gather critical=power(27%) energy=86
t=9990 A0 gather critical=power(27%) energy=86
t=10305 A1 noop critical=power(25%) energy=90
t=10317 A1 process critical=power(25%) energy=92
t=10320 A0 noop critical=power(25%) energy=90
t=10321 A0 process critical=power(25%) energy=90
t=10348 A1 deposit critical=power(24%) energy=96
t=10352 A0 deposit critical=power(25%) energy=94
t=10353 A0 process critical=power(28%) energy=94
t=10384 A0 deposit critical=power(28%) energy=98
t=10540 A1 gather critical=power(28%) energy=83
t=10576 A0 gather critical=power(28%) energy=85
t=10903 A1 noop critical=power(26%) energy=91
t=10915 A0 noop critical=power(26%) energy=90
t=10927 A1 process critical=power(26%) energy=95
t=10928 A0 process critical=power(26%) energy=92
t=10958 A1 deposit critical=power(26%) energy=99
t=10959 A0 deposit critical=power(27%) energy=96
t=11151 A1 gather critical=power(26%) energy=86
t=11152 A0 gather critical=power(26%) energy=83
t=11491 A1 noop critical=power(24%) energy=91
t=11503 A1 process critical=power(24%) energy=93
t=11504 A0 noop critical=power(24%) energy=90
t=11505 A0 process critical=power(24%) energy=90
t=11534 A1 deposit critical=power(24%) energy=97
t=11536 A0 deposit critical=thermal(26%) energy=94
t=11696 A1 gather critical=thermal(25%) energy=85
t=11698 A0 gather critical=thermal(25%) energy=83
t=11712 A1 gather critical=thermal(25%) energy=85
t=12009 A0 noop critical=thermal(24%) energy=90
t=12021 A1 noop critical=thermal(24%) energy=92
t=12033 A0 process critical=thermal(24%) energy=94
t=12034 A1 process critical=thermal(24%) energy=94
t=12064 A0 deposit critical=thermal(24%) energy=98
t=12065 A1 deposit critical=power(24%) energy=98
t=12067 A1 process critical=power(24%) energy=98
t=12098 A1 deposit critical=power(24%) energy=100
t=12257 A0 gather critical=power(23%) energy=84
t=12290 A1 gather critical=power(22%) energy=86
t=12605 A0 noop critical=power(20%) energy=91
t=12617 A0 process critical=power(20%) energy=93
t=12619 A1 noop critical=power(20%) energy=90
t=12620 A1 process critical=power(20%) energy=90
t=12648 A0 deposit critical=power(20%) energy=97
t=12651 A1 deposit critical=power(22%) energy=94
t=12840 A0 gather critical=power(22%) energy=83
t=12843 A1 gather critical=power(22%) energy=81
t=13194 A0 noop critical=power(20%) energy=91
t=13206 A0 process critical=power(20%) energy=93
t=13209 A1 noop critical=power(20%) energy=90
t=13210 A1 process critical=power(20%) energy=90
t=13237 A0 deposit critical=power(20%) energy=97
t=13241 A1 deposit critical=power(21%) energy=94
t=13429 A0 gather critical=power(20%) energy=83
t=13433 A1 gather critical=power(20%) energy=81
t=13784 A0 noop critical=power(18%) energy=91
t=13796 A0 process critical=power(18%) energy=93
t=13800 A1 noop critical=power(18%) energy=90
t=13801 A1 process critical=power(18%) energy=90
t=13827 A0 deposit critical=power(18%) energy=97
t=13832 A1 deposit critical=power(20%) energy=94
t=14019 A0 gather critical=power(20%) energy=83
t=14024 A1 gather critical=power(20%) energy=81
t=14375 A0 noop critical=power(18%) energy=91
t=14387 A0 process critical=power(18%) energy=93
t=14390 A1 noop critical=power(18%) energy=90
t=14391 A1 process critical=power(18%) energy=90
t=14418 A0 deposit critical=power(17%) energy=97
t=14422 A1 deposit critical=thermal(19%) energy=94
t=14580 A0 gather critical=thermal(18%) energy=85
t=14584 A1 gather critical=thermal(18%) energy=83
t=14881 A0 noop critical=thermal(17%) energy=91
t=14893 A0 process critical=thermal(17%) energy=93
t=14894 A1 noop critical=thermal(17%) energy=90
t=14895 A1 process critical=thermal(17%) energy=90
t=14924 A0 deposit critical=thermal(17%) energy=97
t=14926 A1 deposit critical=power(17%) energy=94
t=15116 A0 gather critical=power(16%) energy=83
t=15118 A1 gather critical=power(16%) energy=81
t=15469 A0 noop critical=power(14%) energy=91
t=15481 A0 process critical=power(14%) energy=93
t=15484 A1 noop critical=power(14%) energy=90
t=15485 A1 process critical=power(14%) energy=90
t=15512 A0 deposit critical=power(14%) energy=97
t=15516 A1 deposit critical=power(16%) energy=94
t=15704 A0 gather critical=power(15%) energy=83
t=15708 A1 gather critical=power(15%) energy=81
t=16059 A0 noop critical=power(13%) energy=91
t=16071 A0 process critical=power(13%) energy=93
t=16074 A1 noop critical=power(13%) energy=90
t=16075 A1 process critical=power(13%) energy=90
t=16102 A0 deposit critical=power(13%) energy=97
t=16106 A1 deposit critical=power(15%) energy=94
t=16268 A1 gather critical=power(15%) energy=83
t=16294 A0 gather critical=power(15%) energy=83
t=16585 A1 noop critical=power(13%) energy=91
t=16597 A1 process critical=power(13%) energy=93
t=16639 A1 deposit critical=power(13%) energy=98
t=16644 A0 noop critical=power(13%) energy=90
t=16645 A0 process critical=power(13%) energy=90
t=16676 A0 deposit critical=power(12%) energy=94
t=16831 A1 gather critical=power(13%) energy=85
t=16868 A0 gather critical=power(13%) energy=81
t=17171 A1 noop critical=power(11%) energy=90
t=17183 A1 process critical=power(11%) energy=92
t=17225 A1 deposit critical=power(11%) energy=98
t=17234 A0 noop critical=power(12%) energy=90
t=17235 A0 process critical=power(12%) energy=90
t=17266 A0 deposit critical=power(12%) energy=94
t=17417 A1 gather critical=thermal(12%) energy=84
t=17428 A0 gather critical=thermal(12%) energy=83
t=17744 A0 noop critical=power(10%) energy=91
t=17756 A0 process critical=power(10%) energy=93
t=17759 A1 noop critical=power(10%) energy=90
t=17760 A1 process critical=power(10%) energy=90
t=17787 A0 deposit critical=power(10%) energy=97
t=17791 A1 deposit critical=power(10%) energy=94
t=17979 A0 gather critical=power(9%) energy=83
t=17983 A1 gather critical=power(9%) energy=81
t=17999 A1 move_to critical=power(9%) energy=80
