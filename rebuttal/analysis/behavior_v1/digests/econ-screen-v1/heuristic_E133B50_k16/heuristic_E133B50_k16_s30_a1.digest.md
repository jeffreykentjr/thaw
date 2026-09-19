## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k16/s30_a1 controller=heuristic condition=heuristic_E133B50_k16 config=econ_m133_b50_1x arm=k16 K=16 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=29.72 cv=1.37 dispatches=606 log_steps=523 deposits(bin)=159
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8735 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=36 P=21 B=15 (OBS t=2000) I=100.0
t=3600 20% T=28 P=11 B=28 (OBS t=3506) I=100.0
t=5400 30% T=23 P=28 B=35 (OBS t=5513) I=100.0
t=7200 40% T=24 P=16 B=36 (OBS t=7000) I=100.0
t=9000 50% T=22 P=23 B=31 (OBS t=9017) I=100.0
t=10800 60% T=20 P=17 B=27 (OBS t=11002) I=100.0
t=12600 70% T=21 P=9 B=23 (OBS t=12515) I=100.0
t=14400 80% T=14 P=12 B=19 (OBS t=14516) I=100.0
t=16200 90% T=13 P=10 B=15 (OBS t=16011) I=100.0
t=18000 100% T=12 P=8 B=11 (OBS t=18001) I=100.0
t=1521 power first <= 25% (controller critical= readout)
t=14362 thermal first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-859 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 176t in 4 spans
t=859-1908 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 182t in 5 spans
t=1908-2913 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 157t in 4 spans
t=2913-3730 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 119t in 4 spans
t=3730-4536 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 146t in 3 spans
t=4536-5567 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 83t in 2 spans
t=5567-6430 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 186t in 4 spans
t=6430-7365 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 176t in 4 spans
t=7365-8194 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 205t in 4 spans
t=8194-9089 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 153t in 3 spans
t=9089-9865 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 162t in 4 spans
t=9865-10588 A0.C12 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 95t in 2 spans
t=10588-11240 A0.C13 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 92t in 2 spans
t=11240-12046 A0.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 145t in 4 spans
t=12046-12929 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 179t in 4 spans
t=12929-13873 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 242t in 5 spans
t=13873-14688 A0.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 172t in 4 spans
t=14688-15542 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 139t in 4 spans
t=15542-16094 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 33t in 1 spans
t=16094-16932 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 107t in 2 spans
t=16932-17732 A0.C21 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 177t in 4 spans
t=17732-18001 A0.C22 Z0>Z3 150t | gather x2 Z3(P)x2
t=0-18000 A0 SUMMARY cycles=22 gathers/trip={1: 1, 2: 2, 3: 1, 4: 18} zone_lanes={'T': 32, 'B/T': 12, 'P': 36} mean_cycle=817t idle=3126t (17.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 80, 'noop': 21, 'process': 78, 'deposit': 78}
t=31-905 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 171t in 4 spans
t=905-1833 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 219t in 4 spans
t=1833-2821 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 103t in 2 spans
t=2821-3651 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 111t in 3 spans
t=3651-4505 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 166t in 4 spans
t=4505-5550 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 102t in 2 spans
t=5550-6409 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 165t in 3 spans
t=6409-7345 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 176t in 3 spans
t=7345-8160 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 192t in 4 spans
t=8160-9007 A1.C10 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 234t in 4 spans
t=9007-9773 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 119t in 3 spans
t=9773-10626 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 175t in 4 spans
t=10626-11266 A1.C13 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 107t in 3 spans
t=11266-12085 A1.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 144t in 4 spans
t=12085-12970 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 161t in 4 spans
t=12970-13922 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 275t in 5 spans
t=13922-14710 A1.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 127t in 3 spans
t=14710-15573 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 159t in 4 spans
t=15573-16391 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 115t in 3 spans
t=16391-17173 A1.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 154t in 4 spans
t=17173-18001 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 106t in 3 spans
t=0-18000 A1 SUMMARY cycles=21 gathers/trip={2: 1, 3: 1, 4: 19} zone_lanes={'T': 28, 'P': 45, 'B/T': 8} mean_cycle=856t idle=3281t (18.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 81, 'noop': 21, 'process': 81, 'deposit': 81}

## E. EVENT LOG
t=0 E.1 warn: 11 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18001 E.2 end of metrics log outcome=win
t=17732-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17732 A1 process critical=power(11%) energy=99
t=17769 A1 deposit critical=power(11%) energy=100
t=17785 A1 process critical=power(14%) energy=100
t=17825 A1 deposit critical=power(14%) energy=100
t=17846 A1 process critical=power(15%) energy=100
t=17891 A1 deposit critical=power(15%) energy=100
t=17915 A1 process critical=power(16%) energy=100
t=17933 A0 gather critical=power(16%) energy=100
t=17955 A1 deposit critical=power(16%) energy=100
t=17980 A0 gather critical=power(17%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=50 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 15, 'deposit': 13} bin_action_starts=39 | per-agent A0:24 A1:26
t=1800-3600 log_steps=51 {'deposit': 16, 'process': 15, 'gather': 16, 'noop': 4} bin_action_starts=39 | per-agent A0:25 A1:26
t=3600-5400 log_steps=48 {'process': 14, 'deposit': 14, 'gather': 16, 'noop': 4} bin_action_starts=38 | per-agent A0:25 A1:23
t=5400-7200 log_steps=55 {'process': 17, 'deposit': 18, 'gather': 16, 'noop': 4} bin_action_starts=41 | per-agent A0:27 A1:28
t=7200-9000 log_steps=53 {'process': 17, 'deposit': 17, 'gather': 15, 'noop': 4} bin_action_starts=41 | per-agent A0:28 A1:25
t=9000-10800 log_steps=52 {'process': 16, 'deposit': 16, 'gather': 16, 'noop': 4} bin_action_starts=41 | per-agent A0:26 A1:26
t=10800-12600 log_steps=48 {'gather': 19, 'noop': 5, 'process': 12, 'deposit': 12} bin_action_starts=41 | per-agent A0:24 A1:24
t=12600-14400 log_steps=52 {'process': 16, 'noop': 4, 'deposit': 16, 'gather': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=14400-16200 log_steps=55 {'noop': 5, 'process': 19, 'deposit': 18, 'gather': 13} bin_action_starts=41 | per-agent A0:25 A1:30
t=16200-18000 log_steps=59 {'deposit': 19, 'process': 18, 'gather': 18, 'noop': 4} bin_action_starts=44 | per-agent A0:28 A1:31
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:2 4000:1 5000:1 6000:1 7000:3 8000:2 9000:1 11000:2 13000:1 14000:1 16000:3 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 15/161

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=11 A1 move_to critical=thermal(40%) energy=100
t=165 A0 gather critical=thermal(38%) energy=100
t=180 A1 gather critical=thermal(38%) energy=100
t=221 A0 gather critical=thermal(38%) energy=99
t=236 A1 gather critical=thermal(38%) energy=99
t=252 A0 gather critical=thermal(37%) energy=98
t=271 A1 gather critical=thermal(37%) energy=98
t=295 A0 gather critical=thermal(37%) energy=97
t=324 A1 gather critical=thermal(37%) energy=97
t=532 A0 noop critical=thermal(35%) energy=92
t=543 A0 process critical=thermal(35%) energy=93
t=573 A1 noop critical=thermal(34%) energy=93
t=593 A0 deposit critical=thermal(34%) energy=100
t=605 A1 process critical=biofilter(37%) energy=98
t=626 A0 process critical=biofilter(37%) energy=100
t=645 A1 deposit critical=biofilter(37%) energy=100
t=656 A1 process critical=biofilter(37%) energy=100
t=685 A0 deposit critical=biofilter(37%) energy=100
t=690 A0 process critical=biofilter(37%) energy=100
t=713 A1 deposit critical=biofilter(37%) energy=100
t=726 A1 process critical=biofilter(37%) energy=100
t=751 A0 deposit critical=biofilter(37%) energy=100
t=771 A0 process critical=biofilter(36%) energy=100
t=798 A1 deposit critical=biofilter(36%) energy=100
t=799 A1 process critical=biofilter(36%) energy=100
t=814 A0 deposit critical=biofilter(36%) energy=100
t=852 A1 deposit critical=power(36%) energy=100
t=1094 A1 gather critical=power(32%) energy=100
t=1126 A0 gather critical=power(32%) energy=100
t=1141 A1 gather critical=power(31%) energy=100
t=1146 A0 gather critical=power(31%) energy=99
t=1169 A1 gather critical=power(31%) energy=99
t=1179 A0 gather critical=power(31%) energy=99
t=1189 A1 gather critical=power(31%) energy=99
t=1208 A0 gather critical=power(30%) energy=98
t=1455 A1 noop critical=power(26%) energy=93
t=1474 A1 process critical=power(26%) energy=95
t=1521 A1 deposit critical=power(25%) energy=100
t=1552 A1 process critical=power(31%) energy=100
t=1586 A0 noop critical=power(30%) energy=91
t=1601 A1 deposit critical=power(30%) energy=100
t=1632 A0 process critical=biofilter(32%) energy=98
t=1658 A1 process critical=biofilter(32%) energy=100
t=1686 A0 deposit critical=biofilter(32%) energy=100
t=1700 A0 process critical=biofilter(32%) energy=100
t=1718 A1 deposit critical=biofilter(32%) energy=100
t=1747 A1 process critical=biofilter(32%) energy=100
t=1755 A0 deposit critical=biofilter(32%) energy=100
t=1775 A0 process critical=biofilter(32%) energy=100
t=1801 A1 deposit critical=biofilter(32%) energy=100
t=1830 A0 deposit critical=biofilter(32%) energy=100
t=1831 A0 process critical=biofilter(32%) energy=100
t=1863 A0 deposit critical=biofilter(31%) energy=100
t=2086 A1 gather critical=biofilter(30%) energy=100
t=2105 A1 gather critical=biofilter(30%) energy=99
t=2121 A1 gather critical=biofilter(30%) energy=99
t=2153 A1 gather critical=biofilter(30%) energy=98
t=2172 A0 gather critical=biofilter(30%) energy=100
t=2202 A0 gather critical=biofilter(30%) energy=99
t=2220 A0 gather critical=biofilter(30%) energy=99
t=2237 A0 gather critical=biofilter(30%) energy=98
t=2534 A1 noop critical=biofilter(28%) energy=90
t=2544 A1 process critical=biofilter(28%) energy=92
t=2585 A1 deposit critical=biofilter(28%) energy=97
t=2587 A1 process critical=power(32%) energy=97
t=2604 A0 noop critical=power(31%) energy=91
t=2616 A0 process critical=power(31%) energy=92
t=2631 A1 deposit critical=power(31%) energy=100
t=2651 A1 process critical=power(31%) energy=100
t=2667 A0 deposit critical=power(30%) energy=99
t=2674 A0 process critical=power(30%) energy=100
t=2706 A1 deposit critical=power(30%) energy=100
t=2732 A0 deposit critical=power(29%) energy=100
t=2750 A1 process critical=power(29%) energy=100
t=2767 A0 process critical=power(29%) energy=100
t=2790 A1 deposit critical=power(28%) energy=100
t=2824 A0 deposit critical=power(28%) energy=100
t=2832 A0 process critical=power(28%) energy=100
t=2877 A0 deposit critical=power(27%) energy=100
t=2995 A1 gather critical=power(25%) energy=100
t=3012 A1 gather critical=power(25%) energy=100
t=3038 A1 gather critical=power(24%) energy=99
t=3069 A1 gather critical=power(24%) energy=99
t=3094 A0 gather critical=power(23%) energy=100
t=3131 A0 gather critical=power(23%) energy=100
t=3158 A0 gather critical=power(22%) energy=99
t=3180 A0 gather critical=power(22%) energy=99
t=3360 A1 noop critical=power(19%) energy=93
t=3380 A1 process critical=power(19%) energy=96
t=3426 A1 deposit critical=power(18%) energy=100
t=3447 A0 noop critical=power(23%) energy=93
t=3459 A1 process critical=power(23%) energy=100
t=3477 A0 process critical=power(23%) energy=97
t=3506 A1 deposit critical=power(23%) energy=100
t=3521 A1 process critical=power(28%) energy=100
t=3529 A0 deposit critical=power(28%) energy=100
t=3537 A0 process critical=power(34%) energy=100
t=3562 A1 deposit critical=power(34%) energy=100
t=3571 A1 process critical=power(39%) energy=100
t=3589 A0 deposit critical=power(39%) energy=100
t=3601 A0 process critical=power(45%) energy=100
t=3620 A1 deposit critical=power(45%) energy=100
t=3632 A0 deposit critical=power(50%) energy=100
t=3656 A0 process critical=biofilter(55%) energy=100
t=3688 A0 deposit critical=biofilter(55%) energy=100
t=3825 A1 gather critical=thermal(54%) energy=100
t=3845 A1 gather critical=thermal(54%) energy=100
t=3868 A1 gather critical=thermal(53%) energy=99
t=3880 A0 gather critical=thermal(53%) energy=100
t=3913 A1 gather critical=thermal(53%) energy=99
t=3937 A0 gather critical=thermal(53%) energy=99
t=3982 A0 gather critical=thermal(52%) energy=98
t=4009 A0 gather critical=thermal(52%) energy=97
t=4196 A1 noop critical=thermal(50%) energy=92
t=4199 A1 process critical=thermal(50%) energy=92
t=4227 A0 noop critical=thermal(50%) energy=91
t=4232 A0 process critical=thermal(50%) energy=91
t=4260 A1 deposit critical=thermal(49%) energy=100
t=4302 A1 process critical=thermal(49%) energy=100
t=4311 A0 deposit critical=thermal(49%) energy=100
t=4337 A0 process critical=biofilter(52%) energy=100
t=4354 A1 deposit critical=biofilter(52%) energy=100
t=4364 A1 process critical=biofilter(52%) energy=100
t=4390 A0 deposit critical=biofilter(52%) energy=100
t=4400 A0 process critical=biofilter(52%) energy=100
t=4413 A1 deposit critical=biofilter(52%) energy=100
t=4422 A1 process critical=biofilter(52%) energy=100
t=4437 A0 deposit critical=biofilter(52%) energy=100
t=4448 A0 process critical=biofilter(52%) energy=100
t=4458 A1 deposit critical=biofilter(51%) energy=100
t=4508 A0 deposit critical=biofilter(51%) energy=100
t=4760 A1 gather critical=biofilter(50%) energy=100
t=4784 A1 gather critical=biofilter(50%) energy=99
t=4794 A0 gather critical=biofilter(50%) energy=100
t=4813 A1 gather critical=biofilter(50%) energy=99
t=4833 A0 gather critical=biofilter(50%) energy=99
t=4856 A1 gather critical=biofilter(50%) energy=98
t=4872 A0 gather critical=biofilter(50%) energy=99
t=4902 A0 gather critical=biofilter(49%) energy=98
t=5248 A1 noop critical=biofilter(48%) energy=93
t=5278 A0 noop critical=biofilter(48%) energy=92
t=5309 A1 process critical=biofilter(48%) energy=100
t=5327 A0 process critical=biofilter(47%) energy=99
t=5340 A1 deposit critical=biofilter(47%) energy=100
t=5359 A1 process critical=thermal(48%) energy=100
t=5364 A0 deposit critical=thermal(48%) energy=100
t=5391 A0 process critical=thermal(48%) energy=100
t=5393 A1 deposit critical=thermal(48%) energy=100
t=5413 A1 process critical=thermal(48%) energy=100
t=5424 A0 deposit critical=thermal(48%) energy=100
t=5442 A0 process critical=thermal(48%) energy=100
t=5447 A1 deposit critical=thermal(48%) energy=100
t=5459 A1 process critical=thermal(47%) energy=100
t=5488 A0 deposit critical=thermal(47%) energy=100
t=5496 A0 process critical=thermal(47%) energy=100
t=5513 A1 deposit critical=thermal(47%) energy=100
t=5537 A0 deposit critical=thermal(47%) energy=100
t=5704 A1 gather critical=thermal(45%) energy=100
t=5719 A0 gather critical=thermal(45%) energy=100
t=5743 A1 gather critical=thermal(45%) energy=99
t=5753 A0 gather critical=thermal(44%) energy=99
t=5777 A1 gather critical=thermal(44%) energy=98
t=5797 A0 gather critical=thermal(44%) energy=98
t=5821 A1 gather critical=thermal(44%) energy=97
t=5855 A0 gather critical=thermal(43%) energy=97
t=6064 A1 noop critical=thermal(41%) energy=90
t=6082 A0 noop critical=thermal(41%) energy=90
t=6109 A1 process critical=thermal(41%) energy=97
t=6132 A0 process critical=thermal(41%) energy=98
t=6148 A1 deposit critical=thermal(41%) energy=100
t=6161 A1 process critical=thermal(42%) energy=100
t=6181 A0 deposit critical=thermal(42%) energy=100
t=6216 A0 process critical=thermal(44%) energy=100
t=6232 A1 deposit critical=thermal(44%) energy=100
t=6247 A1 process critical=power(44%) energy=100
t=6248 A0 deposit critical=power(44%) energy=100
t=6271 A0 process critical=power(43%) energy=100
t=6286 A1 deposit critical=power(43%) energy=100
t=6295 A1 process critical=power(43%) energy=100
t=6317 A0 deposit critical=power(42%) energy=100
t=6323 A0 process critical=power(42%) energy=100
t=6353 A1 deposit critical=power(42%) energy=100
t=6365 A0 deposit critical=power(42%) energy=100
t=6581 A1 gather critical=power(38%) energy=100
t=6614 A0 gather critical=power(38%) energy=100
t=6632 A1 gather critical=power(37%) energy=100
t=6650 A0 gather critical=power(37%) energy=100
t=6682 A1 gather critical=power(36%) energy=99
t=6709 A0 gather critical=power(36%) energy=99
t=6723 A1 gather critical=power(36%) energy=99
t=6733 A0 gather critical=power(36%) energy=99
t=7000 A1 noop critical=power(31%) energy=93
t=7032 A0 noop critical=power(31%) energy=96
t=7068 A1 process critical=power(30%) energy=100
t=7085 A0 process critical=power(30%) energy=100
t=7108 A1 deposit critical=power(29%) energy=100
t=7119 A1 process critical=power(35%) energy=100
t=7123 A0 deposit critical=power(35%) energy=100
t=7148 A0 process critical=power(41%) energy=100
t=7155 A1 deposit critical=power(41%) energy=100
t=7157 A1 process critical=thermal(46%) energy=100
t=7194 A0 deposit critical=power(46%) energy=100
t=7199 A1 deposit critical=thermal(46%) energy=100
t=7206 A0 process critical=thermal(46%) energy=100
t=7224 A1 process critical=thermal(46%) energy=100
t=7259 A0 deposit critical=thermal(45%) energy=100
t=7270 A1 deposit critical=thermal(45%) energy=100
t=7298 A0 process critical=thermal(45%) energy=100
t=7333 A0 deposit critical=thermal(45%) energy=100
t=7498 A1 gather critical=thermal(43%) energy=100
t=7508 A0 gather critical=thermal(43%) energy=100
t=7520 A1 gather critical=thermal(43%) energy=99
t=7547 A0 gather critical=thermal(43%) energy=99
t=7557 A1 gather critical=thermal(42%) energy=98
t=7581 A0 gather critical=thermal(42%) energy=98
t=7584 A1 gather critical=thermal(42%) energy=97
t=7601 A0 gather critical=thermal(42%) energy=97
t=7812 A1 noop critical=thermal(40%) energy=90
t=7830 A0 noop critical=thermal(40%) energy=91
t=7841 A1 process critical=thermal(40%) energy=95
t=7849 A0 process critical=thermal(40%) energy=94
t=7884 A1 deposit critical=thermal(39%) energy=100
t=7899 A0 deposit critical=thermal(41%) energy=100
t=7905 A1 process critical=thermal(43%) energy=100
t=7911 A0 process critical=thermal(43%) energy=100
t=7948 A1 deposit critical=thermal(43%) energy=100
t=7964 A0 deposit critical=thermal(44%) energy=100
t=7980 A1 process critical=thermal(46%) energy=100
t=7984 A0 process critical=thermal(46%) energy=100
t=8023 A1 deposit critical=thermal(46%) energy=100
t=8058 A0 deposit critical=power(46%) energy=100
t=8094 A1 process critical=power(45%) energy=100
t=8113 A0 process critical=power(45%) energy=100
t=8133 A1 deposit critical=power(45%) energy=100
t=8149 A0 deposit critical=power(44%) energy=100
t=8337 A1 gather critical=power(41%) energy=100
t=8354 A1 gather critical=power(41%) energy=100
t=8387 A0 gather critical=power(40%) energy=100
t=8402 A1 gather critical=power(40%) energy=99
t=8423 A0 gather critical=power(40%) energy=100
t=8459 A0 gather critical=power(39%) energy=99
t=8487 A0 gather critical=power(39%) energy=99
t=8663 A1 noop critical=power(36%) energy=90
t=8694 A1 process critical=power(35%) energy=95
t=8751 A0 noop critical=power(34%) energy=91
t=8778 A1 deposit critical=power(34%) energy=100
t=8796 A0 process critical=power(40%) energy=98
t=8817 A1 process critical=power(39%) energy=100
t=8858 A0 deposit critical=power(39%) energy=100
t=8884 A1 deposit critical=power(40%) energy=100
t=8906 A0 process critical=power(42%) energy=100
t=8919 A1 process critical=power(42%) energy=100
t=8943 A0 deposit critical=power(41%) energy=100
t=8964 A0 process critical=power(43%) energy=100
t=8970 A1 deposit critical=power(43%) energy=100
t=8997 A0 deposit critical=thermal(44%) energy=100
t=9017 A0 process critical=thermal(44%) energy=100
t=9048 A0 deposit critical=thermal(44%) energy=100
t=9166 A1 gather critical=thermal(42%) energy=100
t=9193 A1 gather critical=thermal(42%) energy=99
t=9217 A1 gather critical=thermal(42%) energy=98
t=9238 A0 gather critical=thermal(42%) energy=100
t=9252 A1 gather critical=thermal(41%) energy=97
t=9275 A0 gather critical=thermal(41%) energy=99
t=9302 A0 gather critical=thermal(41%) energy=98
t=9327 A0 gather critical=thermal(41%) energy=97
t=9487 A1 noop critical=thermal(39%) energy=93
t=9491 A1 process critical=thermal(39%) energy=93
t=9529 A1 deposit critical=thermal(39%) energy=98
t=9543 A0 noop critical=power(39%) energy=90
t=9571 A1 process critical=power(39%) energy=100
t=9585 A0 process critical=power(39%) energy=96
t=9610 A1 deposit critical=power(38%) energy=100
t=9629 A1 process critical=power(38%) energy=100
t=9651 A0 deposit critical=power(38%) energy=100
t=9658 A0 process critical=power(38%) energy=100
t=9677 A1 deposit critical=power(37%) energy=100
t=9682 A1 process critical=power(37%) energy=100
t=9706 A0 deposit critical=power(37%) energy=100
t=9736 A0 process critical=power(36%) energy=100
t=9750 A1 deposit critical=power(36%) energy=100
t=9773 A0 deposit critical=power(36%) energy=100
t=9795 A0 process critical=power(35%) energy=100
t=9832 A0 deposit critical=power(35%) energy=100
t=9946 A1 gather critical=power(33%) energy=100
t=9967 A1 gather critical=power(33%) energy=100
t=9996 A1 gather critical=power(32%) energy=99
t=10030 A1 gather critical=power(32%) energy=99
t=10043 A0 gather critical=power(31%) energy=100
t=10072 A0 gather critical=power(31%) energy=100
t=10095 A0 gather critical=power(30%) energy=99
t=10287 A1 noop critical=power(27%) energy=91
t=10311 A1 process critical=power(27%) energy=94
t=10348 A0 noop critical=power(26%) energy=92
t=10350 A1 deposit critical=power(26%) energy=100
t=10368 A0 process critical=power(32%) energy=95
t=10378 A1 process critical=power(32%) energy=100
t=10402 A0 deposit critical=power(31%) energy=100
t=10413 A0 process critical=power(33%) energy=100
t=10421 A1 deposit critical=power(33%) energy=100
t=10447 A1 process critical=power(35%) energy=100
t=10468 A0 deposit critical=power(34%) energy=100
t=10484 A0 process critical=power(36%) energy=100
t=10505 A1 deposit critical=power(36%) energy=100
t=10530 A1 process critical=power(37%) energy=100
t=10547 A0 deposit critical=power(37%) energy=100
t=10589 A1 deposit critical=power(38%) energy=100
t=10761 A0 gather critical=power(38%) energy=100
t=10805 A0 gather critical=power(37%) energy=100
t=10813 A1 gather critical=power(37%) energy=100
t=10838 A1 gather critical=power(36%) energy=100
t=11058 A0 noop critical=power(33%) energy=91
t=11068 A0 process critical=power(32%) energy=93
t=11079 A1 noop critical=power(32%) energy=91
t=11105 A1 process critical=power(32%) energy=95
t=11126 A0 deposit critical=power(32%) energy=100
t=11137 A0 process critical=power(35%) energy=100
t=11152 A1 deposit critical=power(35%) energy=100
t=11164 A1 process critical=power(37%) energy=100
t=11186 A0 deposit critical=power(37%) energy=100
t=11233 A1 deposit critical=thermal(38%) energy=100
t=11382 A0 gather critical=thermal(36%) energy=100
t=11414 A0 gather critical=thermal(36%) energy=99
t=11432 A1 gather critical=thermal(36%) energy=100
t=11452 A0 gather critical=thermal(35%) energy=98
t=11467 A1 gather critical=thermal(35%) energy=99
t=11503 A0 gather critical=thermal(35%) energy=97
t=11528 A1 gather critical=thermal(35%) energy=98
t=11559 A1 gather critical=thermal(34%) energy=97
t=11741 A0 noop critical=power(31%) energy=91
t=11761 A0 process critical=power(31%) energy=94
t=11779 A1 noop critical=power(31%) energy=90
t=11801 A1 process critical=power(30%) energy=93
t=11814 A0 deposit critical=power(30%) energy=100
t=11825 A0 process critical=power(30%) energy=100
t=11843 A1 deposit critical=power(30%) energy=99
t=11858 A1 process critical=power(30%) energy=100
t=11880 A0 deposit critical=power(29%) energy=100
t=11903 A0 process critical=power(29%) energy=100
t=11916 A1 deposit critical=power(29%) energy=100
t=11929 A1 process critical=power(28%) energy=100
t=11946 A0 deposit critical=power(28%) energy=100
t=11959 A0 process critical=power(28%) energy=100
t=11977 A1 deposit critical=power(28%) energy=100
t=11985 A1 process critical=power(27%) energy=100
t=12002 A0 deposit critical=power(27%) energy=100
t=12051 A1 deposit critical=power(26%) energy=100
t=12218 A0 gather critical=power(24%) energy=100
t=12240 A0 gather critical=power(23%) energy=100
t=12267 A1 gather critical=power(23%) energy=100
t=12291 A0 gather critical=power(22%) energy=99
t=12304 A1 gather critical=power(22%) energy=100
t=12332 A0 gather critical=power(22%) energy=99
t=12352 A1 gather critical=power(21%) energy=99
t=12379 A1 gather critical=power(21%) energy=99
t=12589 A0 noop critical=power(18%) energy=90
t=12610 A0 process critical=power(17%) energy=93
t=12646 A1 noop critical=power(17%) energy=91
t=12664 A0 deposit critical=power(16%) energy=100
t=12676 A1 process critical=power(22%) energy=95
t=12689 A0 process critical=power(22%) energy=100
t=12711 A1 deposit critical=power(22%) energy=100
t=12729 A1 process critical=power(23%) energy=100
t=12748 A0 deposit critical=power(23%) energy=100
t=12757 A0 process critical=power(25%) energy=100
t=12779 A1 deposit critical=power(24%) energy=100
t=12801 A1 process critical=power(26%) energy=100
t=12830 A0 deposit critical=power(26%) energy=100
t=12851 A0 process critical=power(27%) energy=100
t=12860 A1 deposit critical=power(27%) energy=100
t=12871 A1 process critical=power(29%) energy=100
t=12896 A0 deposit critical=power(29%) energy=100
t=12932 A1 deposit critical=power(30%) energy=100
t=13124 A0 gather critical=power(29%) energy=100
t=13145 A1 gather critical=power(28%) energy=100
t=13170 A0 gather critical=power(28%) energy=100
t=13177 A1 gather critical=power(28%) energy=100
t=13190 A0 gather critical=power(28%) energy=99
t=13212 A1 gather critical=power(27%) energy=99
t=13219 A0 gather critical=power(27%) energy=99
t=13234 A1 gather critical=power(27%) energy=99
t=13491 A0 noop critical=power(23%) energy=91
t=13507 A1 noop critical=power(22%) energy=90
t=13530 A0 process critical=power(22%) energy=97
t=13545 A1 process critical=power(22%) energy=96
t=13570 A0 deposit critical=power(21%) energy=100
t=13591 A0 process critical=power(25%) energy=100
t=13622 A1 deposit critical=power(25%) energy=100
t=13659 A0 deposit critical=power(26%) energy=100
t=13678 A1 process critical=power(28%) energy=100
t=13692 A0 process critical=power(27%) energy=100
t=13712 A1 deposit critical=power(27%) energy=100
t=13738 A1 process critical=power(29%) energy=100
t=13764 A0 deposit critical=power(28%) energy=100
t=13768 A0 process critical=power(30%) energy=100
t=13793 A1 deposit critical=power(30%) energy=100
t=13802 A1 process critical=thermal(30%) energy=100
t=13827 A0 deposit critical=thermal(30%) energy=100
t=13879 A1 deposit critical=thermal(29%) energy=100
t=14021 A0 gather critical=thermal(28%) energy=100
t=14048 A0 gather critical=thermal(28%) energy=99
t=14074 A1 gather critical=thermal(27%) energy=100
t=14098 A0 gather critical=thermal(27%) energy=98
t=14126 A1 gather critical=thermal(27%) energy=99
t=14134 A0 gather critical=thermal(27%) energy=97
t=14149 A1 gather critical=thermal(27%) energy=98
t=14179 A1 gather critical=thermal(26%) energy=97
t=14362 A0 noop critical=thermal(24%) energy=91
t=14404 A1 noop critical=thermal(24%) energy=92
t=14416 A0 process critical=thermal(24%) energy=99
t=14419 A1 process critical=thermal(24%) energy=94
t=14448 A0 deposit critical=thermal(24%) energy=100
t=14460 A0 process critical=power(25%) energy=100
t=14486 A1 deposit critical=power(24%) energy=100
t=14498 A1 process critical=power(24%) energy=100
t=14516 A0 deposit critical=power(24%) energy=100
t=14537 A0 process critical=power(24%) energy=100
t=14542 A1 deposit critical=power(24%) energy=100
t=14577 A1 process critical=power(23%) energy=100
t=14593 A0 deposit critical=power(23%) energy=100
t=14609 A0 process critical=power(22%) energy=100
t=14614 A1 deposit critical=power(22%) energy=100
t=14631 A1 process critical=power(22%) energy=100
t=14646 A0 deposit critical=power(22%) energy=100
t=14669 A1 deposit critical=power(21%) energy=100
t=14874 A0 gather critical=power(18%) energy=100
t=14905 A1 gather critical=power(18%) energy=100
t=14935 A0 gather critical=power(17%) energy=100
t=14947 A1 gather critical=power(17%) energy=100
t=14962 A0 gather critical=power(17%) energy=99
t=14982 A1 gather critical=power(16%) energy=99
t=14993 A0 gather critical=power(16%) energy=99
t=15002 A1 gather critical=power(16%) energy=99
t=15244 A0 noop critical=power(12%) energy=91
t=15264 A1 noop critical=power(12%) energy=92
t=15279 A0 process critical=power(11%) energy=96
t=15301 A1 process critical=power(11%) energy=97
t=15314 A0 deposit critical=power(11%) energy=100
t=15328 A0 process critical=power(17%) energy=100
t=15333 A1 deposit critical=power(17%) energy=100
t=15341 A1 process critical=power(18%) energy=100
t=15363 A0 deposit critical=power(18%) energy=100
t=15384 A0 process critical=power(20%) energy=100
t=15405 A1 deposit critical=power(19%) energy=100
t=15428 A1 process critical=power(21%) energy=100
t=15437 A0 deposit critical=power(21%) energy=100
t=15456 A0 process critical=power(23%) energy=100
t=15472 A1 deposit critical=power(22%) energy=100
t=15492 A1 process critical=power(24%) energy=100
t=15507 A0 deposit critical=power(24%) energy=100
t=15536 A1 deposit critical=power(25%) energy=100
t=15731 A0 gather critical=power(24%) energy=100
t=15749 A1 gather critical=power(24%) energy=100
t=15784 A1 gather critical=power(23%) energy=100
t=15805 A1 gather critical=power(23%) energy=99
t=15831 A1 gather critical=power(22%) energy=99
t=15988 A0 noop critical=power(20%) energy=91
t=16011 A0 process critical=power(19%) energy=94
t=16051 A0 deposit critical=power(19%) energy=100
t=16092 A1 noop critical=power(22%) energy=91
t=16113 A1 process critical=power(22%) energy=94
t=16145 A1 deposit critical=power(21%) energy=98
t=16172 A1 process critical=power(23%) energy=100
t=16220 A1 deposit critical=power(22%) energy=100
t=16225 A1 process critical=thermal(24%) energy=100
t=16267 A0 gather critical=power(23%) energy=100
t=16284 A1 deposit critical=power(23%) energy=100
t=16303 A0 gather critical=thermal(23%) energy=100
t=16310 A1 process critical=thermal(23%) energy=100
t=16323 A0 gather critical=thermal(23%) energy=99
t=16341 A1 deposit critical=thermal(23%) energy=100
t=16358 A0 gather critical=thermal(22%) energy=99
t=16535 A1 gather critical=thermal(21%) energy=100
t=16570 A1 gather critical=thermal(20%) energy=99
t=16611 A1 gather critical=thermal(20%) energy=98
t=16627 A0 noop critical=thermal(20%) energy=92
t=16638 A1 gather critical=thermal(20%) energy=97
t=16646 A0 process critical=thermal(20%) energy=94
t=16688 A0 deposit critical=thermal(19%) energy=100
t=16691 A0 process critical=thermal(19%) energy=100
t=16737 A0 deposit critical=thermal(19%) energy=100
t=16755 A0 process critical=thermal(18%) energy=100
t=16797 A0 deposit critical=thermal(18%) energy=100
t=16809 A0 process critical=thermal(18%) energy=100
t=16857 A1 noop critical=thermal(17%) energy=91
t=16888 A0 deposit critical=thermal(17%) energy=100
t=16889 A1 process critical=thermal(17%) energy=96
t=16932 A1 deposit critical=thermal(17%) energy=100
t=16959 A1 process critical=thermal(20%) energy=100
t=17015 A1 deposit critical=thermal(20%) energy=100
t=17017 A1 process critical=thermal(22%) energy=100
t=17056 A1 deposit critical=thermal(21%) energy=100
t=17069 A1 process critical=power(22%) energy=100
t=17079 A0 gather critical=power(22%) energy=100
t=17099 A0 gather critical=power(22%) energy=99
t=17120 A1 deposit critical=power(21%) energy=100
t=17128 A0 gather critical=power(21%) energy=98
t=17169 A0 gather critical=power(20%) energy=97
t=17347 A1 gather critical=power(18%) energy=100
t=17369 A1 gather critical=power(17%) energy=100
t=17394 A1 gather critical=power(17%) energy=99
t=17403 A0 noop critical=power(17%) energy=91
t=17415 A0 process critical=power(16%) energy=92
t=17429 A1 gather critical=power(16%) energy=99
t=17456 A0 deposit critical=power(16%) energy=98
t=17481 A0 process critical=power(15%) energy=100
t=17517 A0 deposit critical=power(15%) energy=100
t=17542 A0 process critical=power(14%) energy=100
t=17608 A0 deposit critical=power(13%) energy=100
t=17620 A0 process critical=power(13%) energy=100
t=17662 A0 deposit critical=power(12%) energy=100
t=17696 A1 noop critical=power(12%) energy=94
t=17732 A1 process critical=power(11%) energy=99
t=17769 A1 deposit critical=power(11%) energy=100
t=17785 A1 process critical=power(14%) energy=100
t=17825 A1 deposit critical=power(14%) energy=100
t=17846 A1 process critical=power(15%) energy=100
t=17891 A1 deposit critical=power(15%) energy=100
t=17915 A1 process critical=power(16%) energy=100
t=17933 A0 gather critical=power(16%) energy=100
t=17955 A1 deposit critical=power(16%) energy=100
t=17980 A0 gather critical=power(17%) energy=100
