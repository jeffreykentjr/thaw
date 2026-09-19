## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k8/s1_a1 controller=heuristic condition=heuristic_E133B50_k8 config=econ_m133_b50_1x arm=k8 K=8 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=26.19 cv=1.78 dispatches=687 log_steps=588 deposits(bin)=177
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9503 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2006) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3503) I=100.0
t=5400 30% T=30 P=39 B=39 (OBS t=5501) I=100.0
t=7200 40% T=35 P=34 B=36 (OBS t=7001) I=100.0
t=9000 50% T=45 P=28 B=31 (OBS t=9010) I=100.0
t=10800 60% T=44 P=26 B=37 (OBS t=11003) I=100.0
t=12600 70% T=36 P=26 B=33 (OBS t=12509) I=100.0
t=14400 80% T=47 P=25 B=29 (OBS t=14500) I=100.0
t=16200 90% T=43 P=23 B=29 (OBS t=16000) I=100.0
t=18000 100% T=36 P=23 B=32 (OBS t=18001) I=100.0
t=1513 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-646 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=646-1590 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1590-2338 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 61t in 2 spans
t=2338-3249 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 26t in 1 spans
t=3249-3942 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 29t in 1 spans
t=3942-4835 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4835-5521 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5521-6159 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6159-6858 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6858-7552 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7552-8188 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=8188-8669 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8669-9339 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9339-10041 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 26t in 1 spans
t=10041-10934 A0.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=10934-11685 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 58t in 2 spans
t=11685-12235 A0.C17 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=12235-12935 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 37t in 1 spans
t=12935-13644 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13644-14564 A0.C20 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=14564-15238 A0.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15238-16184 A0.C22 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 94t in 3 spans
t=16184-16864 A0.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=16864-17488 A0.C24 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=17488-17970 A0.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17970-18001 A0.C26 Z0>? ?t | ABORTED no gather
t=0-18000 A0 SUMMARY cycles=26 gathers/trip={0: 1, 1: 2, 2: 1, 3: 1, 4: 21} zone_lanes={'T': 12, 'B/T': 24, 'P': 55} mean_cycle=692t idle=331t (1.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 91, 'noop': 25, 'process': 91, 'deposit': 91}
t=34-669 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=669-1601 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1601-2370 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 104t in 3 spans
t=2370-3267 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3267-3967 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 30t in 1 spans
t=3967-4859 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4859-5543 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5543-6091 A1.C8 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=6091-6627 A1.C9 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=6627-7320 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7320-7973 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=7973-8846 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=8846-9573 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 25t in 1 spans
t=9573-10508 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 26t in 1 spans
t=10508-11009 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11009-11744 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 54t in 2 spans
t=11744-12297 A1.C17 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=12297-13028 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 58t in 2 spans
t=13028-13579 A1.C19 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=13579-14485 A1.C20 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=14485-15181 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15181-16150 A1.C22 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 109t in 3 spans
t=16150-16755 A1.C23 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=16755-17472 A1.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 55t in 2 spans
t=17472-18001 A1.C25 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x1
t=0-18000 A1 SUMMARY cycles=25 gathers/trip={1: 1, 2: 2, 3: 3, 4: 19} zone_lanes={'T': 14, 'B/T': 28, 'P': 48} mean_cycle=719t idle=461t (2.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 90, 'noop': 25, 'process': 87, 'deposit': 86}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18001 E.2 end of metrics log outcome=win
t=17655-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17655 A1 gather critical=power(50%) energy=100
t=17665 A0 gather critical=power(50%) energy=100
t=17673 A1 gather critical=power(50%) energy=100
t=17694 A1 gather critical=power(50%) energy=99
t=17713 A1 gather critical=power(50%) energy=99
t=17904 A0 noop critical=power(46%) energy=91
t=17911 A0 process critical=power(46%) energy=92
t=17946 A0 deposit critical=power(46%) energy=96
t=17957 A1 noop critical=power(48%) energy=91
t=17969 A1 process critical=power(47%) energy=92

## C. CONTROLLER TURN USE
t=0-1800 log_steps=58 {'move_to': 2, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=46 | per-agent A0:29 A1:29
t=1800-3600 log_steps=56 {'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=46 | per-agent A0:28 A1:28
t=3600-5400 log_steps=60 {'noop': 6, 'process': 20, 'deposit': 18, 'gather': 16} bin_action_starts=44 | per-agent A0:30 A1:30
t=5400-7200 log_steps=68 {'deposit': 21, 'process': 20, 'gather': 22, 'noop': 5} bin_action_starts=54 | per-agent A0:35 A1:33
t=7200-9000 log_steps=61 {'deposit': 20, 'process': 19, 'noop': 5, 'gather': 17} bin_action_starts=47 | per-agent A0:30 A1:31
t=9000-10800 log_steps=57 {'gather': 17, 'noop': 5, 'process': 18, 'deposit': 17} bin_action_starts=44 | per-agent A0:30 A1:27
t=10800-12600 log_steps=56 {'deposit': 16, 'process': 15, 'noop': 5, 'gather': 20} bin_action_starts=47 | per-agent A0:29 A1:27
t=12600-14400 log_steps=55 {'noop': 6, 'process': 18, 'deposit': 17, 'gather': 14} bin_action_starts=40 | per-agent A0:29 A1:26
t=14400-16200 log_steps=61 {'process': 20, 'deposit': 21, 'gather': 16, 'noop': 4} bin_action_starts=46 | per-agent A0:32 A1:29
t=16200-18000 log_steps=56 {'gather': 19, 'noop': 6, 'process': 16, 'deposit': 15} bin_action_starts=46 | per-agent A0:27 A1:29
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:2 4000:1 5000:1 6000:1 7000:4 9000:3 10000:1 13000:2 14000:1 15000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 22/181

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=14 A1 move_to critical=thermal(40%) energy=100
t=162 A0 gather critical=thermal(38%) energy=100
t=175 A1 gather critical=thermal(38%) energy=100
t=184 A0 gather critical=thermal(38%) energy=99
t=196 A1 gather critical=thermal(38%) energy=99
t=203 A0 gather critical=thermal(38%) energy=98
t=212 A1 gather critical=thermal(38%) energy=98
t=224 A0 gather critical=thermal(38%) energy=97
t=235 A1 gather critical=thermal(38%) energy=97
t=447 A0 noop critical=thermal(36%) energy=91
t=461 A1 noop critical=thermal(35%) energy=91
t=464 A0 process critical=thermal(35%) energy=94
t=467 A1 process critical=thermal(35%) energy=92
t=495 A0 deposit critical=thermal(35%) energy=98
t=504 A0 process critical=biofilter(38%) energy=99
t=508 A1 deposit critical=biofilter(38%) energy=98
t=518 A1 process critical=biofilter(38%) energy=99
t=536 A0 deposit critical=biofilter(38%) energy=100
t=538 A0 process critical=biofilter(38%) energy=100
t=554 A1 deposit critical=biofilter(37%) energy=100
t=555 A1 process critical=biofilter(37%) energy=100
t=574 A0 deposit critical=biofilter(37%) energy=100
t=581 A0 process critical=biofilter(37%) energy=100
t=589 A1 deposit critical=biofilter(37%) energy=100
t=603 A1 process critical=biofilter(37%) energy=100
t=613 A0 deposit critical=biofilter(37%) energy=100
t=639 A1 deposit critical=biofilter(37%) energy=100
t=899 A0 gather critical=power(35%) energy=100
t=922 A1 gather critical=power(35%) energy=100
t=935 A0 gather critical=power(35%) energy=99
t=938 A1 gather critical=power(35%) energy=99
t=957 A0 gather critical=power(34%) energy=99
t=973 A1 gather critical=power(34%) energy=99
t=980 A0 gather critical=power(34%) energy=98
t=996 A1 gather critical=power(34%) energy=98
t=1366 A0 noop critical=power(28%) energy=92
t=1372 A1 noop critical=power(28%) energy=91
t=1385 A0 process critical=power(27%) energy=94
t=1396 A1 process critical=power(27%) energy=95
t=1421 A0 deposit critical=power(27%) energy=99
t=1427 A0 process critical=power(27%) energy=100
t=1432 A1 deposit critical=power(27%) energy=100
t=1447 A1 process critical=power(26%) energy=100
t=1468 A0 deposit critical=power(26%) energy=100
t=1476 A0 process critical=power(26%) energy=100
t=1480 A1 deposit critical=power(26%) energy=100
t=1488 A1 process critical=power(26%) energy=100
t=1513 A0 deposit critical=power(25%) energy=100
t=1525 A0 process critical=power(25%) energy=100
t=1526 A1 deposit critical=power(25%) energy=100
t=1532 A1 process critical=power(25%) energy=100
t=1562 A0 deposit critical=power(24%) energy=100
t=1565 A1 deposit critical=power(24%) energy=100
t=1765 A0 gather critical=power(21%) energy=100
t=1777 A1 gather critical=power(21%) energy=100
t=1783 A0 gather critical=power(21%) energy=100
t=1796 A1 gather critical=power(21%) energy=100
t=1800 A0 gather critical=power(20%) energy=99
t=1819 A1 gather critical=power(20%) energy=99
t=1833 A0 gather critical=power(20%) energy=99
t=1843 A1 gather critical=power(20%) energy=99
t=2083 A0 noop critical=power(16%) energy=91
t=2093 A1 noop critical=power(16%) energy=91
t=2105 A0 process critical=power(15%) energy=94
t=2110 A1 process critical=power(15%) energy=93
t=2150 A0 deposit critical=power(15%) energy=100
t=2158 A1 deposit critical=power(21%) energy=100
t=2165 A0 process critical=power(26%) energy=100
t=2172 A1 process critical=power(26%) energy=100
t=2206 A0 deposit critical=power(26%) energy=100
t=2217 A1 deposit critical=biofilter(30%) energy=100
t=2226 A0 process critical=biofilter(30%) energy=100
t=2238 A1 process critical=biofilter(30%) energy=100
t=2266 A0 deposit critical=biofilter(30%) energy=100
t=2274 A0 process critical=biofilter(30%) energy=100
t=2289 A1 deposit critical=biofilter(29%) energy=100
t=2304 A1 process critical=biofilter(29%) energy=100
t=2317 A0 deposit critical=biofilter(29%) energy=100
t=2344 A1 deposit critical=biofilter(29%) energy=100
t=2596 A0 gather critical=biofilter(28%) energy=100
t=2618 A0 gather critical=biofilter(28%) energy=99
t=2626 A1 gather critical=biofilter(28%) energy=100
t=2634 A0 gather critical=biofilter(28%) energy=99
t=2646 A1 gather critical=biofilter(28%) energy=99
t=2653 A0 gather critical=biofilter(28%) energy=98
t=2671 A1 gather critical=biofilter(28%) energy=99
t=2691 A1 gather critical=biofilter(28%) energy=98
t=3023 A0 noop critical=biofilter(26%) energy=90
t=3035 A0 process critical=biofilter(26%) energy=92
t=3056 A1 noop critical=biofilter(26%) energy=90
t=3065 A1 process critical=biofilter(26%) energy=92
t=3072 A0 deposit critical=biofilter(26%) energy=97
t=3074 A0 process critical=biofilter(30%) energy=97
t=3106 A1 deposit critical=biofilter(30%) energy=97
t=3112 A0 deposit critical=biofilter(34%) energy=100
t=3115 A1 process critical=biofilter(38%) energy=98
t=3121 A0 process critical=biofilter(38%) energy=100
t=3151 A1 deposit critical=biofilter(38%) energy=100
t=3159 A0 deposit critical=biofilter(41%) energy=100
t=3168 A1 process critical=biofilter(45%) energy=100
t=3173 A0 process critical=biofilter(45%) energy=100
t=3199 A1 deposit critical=biofilter(45%) energy=100
t=3209 A1 process critical=power(45%) energy=100
t=3219 A0 deposit critical=power(45%) energy=100
t=3243 A1 deposit critical=power(45%) energy=100
t=3426 A0 gather critical=power(42%) energy=100
t=3440 A1 gather critical=power(42%) energy=100
t=3451 A0 gather critical=power(41%) energy=100
t=3457 A1 gather critical=power(41%) energy=100
t=3467 A0 gather critical=power(41%) energy=99
t=3479 A1 gather critical=power(41%) energy=99
t=3487 A0 gather critical=power(41%) energy=99
t=3503 A1 gather critical=power(41%) energy=99
t=3729 A0 noop critical=power(37%) energy=90
t=3732 A0 process critical=power(37%) energy=91
t=3756 A1 noop critical=power(36%) energy=91
t=3763 A1 process critical=power(36%) energy=92
t=3772 A0 deposit critical=power(36%) energy=96
t=3776 A0 process critical=power(42%) energy=96
t=3797 A1 deposit critical=power(42%) energy=97
t=3811 A1 process critical=power(48%) energy=99
t=3825 A0 deposit critical=power(47%) energy=100
t=3835 A0 process critical=power(53%) energy=100
t=3842 A1 deposit critical=power(53%) energy=100
t=3847 A1 process critical=biofilter(54%) energy=100
t=3873 A0 deposit critical=biofilter(54%) energy=100
t=3881 A0 process critical=biofilter(54%) energy=100
t=3896 A1 deposit critical=biofilter(54%) energy=100
t=3907 A1 process critical=biofilter(54%) energy=100
t=3915 A0 deposit critical=biofilter(54%) energy=100
t=3938 A1 deposit critical=biofilter(54%) energy=100
t=4197 A0 gather critical=biofilter(53%) energy=100
t=4213 A0 gather critical=biofilter(53%) energy=99
t=4217 A1 gather critical=biofilter(53%) energy=100
t=4234 A0 gather critical=biofilter(53%) energy=99
t=4246 A1 gather critical=biofilter(52%) energy=99
t=4255 A0 gather critical=biofilter(52%) energy=98
t=4267 A1 gather critical=biofilter(52%) energy=99
t=4283 A1 gather critical=biofilter(52%) energy=98
t=4629 A0 noop critical=biofilter(51%) energy=91
t=4637 A0 process critical=biofilter(51%) energy=93
t=4653 A1 noop critical=biofilter(51%) energy=91
t=4660 A1 process critical=biofilter(51%) energy=92
t=4670 A0 deposit critical=biofilter(51%) energy=97
t=4673 A0 process critical=biofilter(55%) energy=97
t=4693 A1 deposit critical=biofilter(54%) energy=96
t=4703 A1 process critical=biofilter(58%) energy=97
t=4709 A0 deposit critical=biofilter(58%) energy=100
t=4724 A0 process critical=biofilter(62%) energy=100
t=4735 A1 deposit critical=biofilter(62%) energy=100
t=4739 A1 process critical=biofilter(66%) energy=100
t=4755 A0 deposit critical=biofilter(66%) energy=100
t=4766 A0 process critical=power(68%) energy=100
t=4779 A1 deposit critical=power(68%) energy=100
t=4785 A1 process critical=power(68%) energy=100
t=4806 A0 deposit critical=power(67%) energy=100
t=4828 A1 deposit critical=power(67%) energy=100
t=5012 A0 gather critical=power(64%) energy=100
t=5029 A0 gather critical=power(64%) energy=100
t=5035 A1 gather critical=power(63%) energy=100
t=5055 A0 gather critical=power(63%) energy=99
t=5068 A1 gather critical=power(63%) energy=100
t=5072 A0 gather critical=power(63%) energy=99
t=5085 A1 gather critical=power(63%) energy=99
t=5107 A1 gather critical=power(62%) energy=99
t=5326 A0 noop critical=power(59%) energy=91
t=5330 A0 process critical=power(59%) energy=92
t=5355 A1 noop critical=power(58%) energy=90
t=5356 A1 process critical=power(58%) energy=90
t=5368 A0 deposit critical=power(58%) energy=97
t=5376 A0 process critical=thermal(62%) energy=98
t=5387 A1 deposit critical=thermal(62%) energy=94
t=5393 A1 process critical=thermal(62%) energy=95
t=5410 A0 deposit critical=thermal(62%) energy=100
t=5411 A0 process critical=thermal(62%) energy=100
t=5424 A1 deposit critical=thermal(61%) energy=99
t=5432 A1 process critical=thermal(61%) energy=100
t=5447 A0 deposit critical=thermal(61%) energy=100
t=5455 A0 process critical=thermal(61%) energy=100
t=5467 A1 deposit critical=thermal(61%) energy=100
t=5480 A1 process critical=thermal(61%) energy=100
t=5492 A0 deposit critical=thermal(61%) energy=100
t=5512 A1 deposit critical=thermal(61%) energy=100
t=5672 A0 gather critical=thermal(59%) energy=100
t=5687 A1 gather critical=thermal(59%) energy=100
t=5692 A0 gather critical=thermal(59%) energy=99
t=5707 A1 gather critical=thermal(59%) energy=99
t=5713 A0 gather critical=thermal(59%) energy=98
t=5724 A1 gather critical=thermal(58%) energy=98
t=5735 A0 gather critical=thermal(58%) energy=97
t=5939 A1 noop critical=thermal(56%) energy=90
t=5942 A1 process critical=thermal(56%) energy=91
t=5954 A0 noop critical=thermal(56%) energy=91
t=5963 A0 process critical=thermal(56%) energy=92
t=5976 A1 deposit critical=thermal(56%) energy=95
t=5984 A1 process critical=thermal(60%) energy=96
t=5999 A0 deposit critical=thermal(60%) energy=97
t=6011 A0 process critical=thermal(64%) energy=99
t=6020 A1 deposit critical=thermal(63%) energy=100
t=6028 A1 process critical=thermal(65%) energy=100
t=6046 A0 deposit critical=thermal(65%) energy=100
t=6059 A0 process critical=thermal(67%) energy=100
t=6070 A1 deposit critical=thermal(67%) energy=100
t=6090 A0 deposit critical=thermal(69%) energy=100
t=6098 A0 process critical=power(70%) energy=100
t=6138 A0 deposit critical=power(69%) energy=100
t=6240 A1 gather critical=power(68%) energy=100
t=6259 A1 gather critical=power(67%) energy=99
t=6286 A1 gather critical=power(67%) energy=98
t=6331 A0 gather critical=power(66%) energy=100
t=6348 A0 gather critical=power(66%) energy=100
t=6369 A0 gather critical=power(66%) energy=99
t=6390 A0 gather critical=power(65%) energy=99
t=6490 A1 noop critical=power(64%) energy=90
t=6495 A1 process critical=power(63%) energy=91
t=6530 A1 deposit critical=power(63%) energy=95
t=6532 A1 process critical=power(63%) energy=96
t=6563 A1 deposit critical=power(62%) energy=100
t=6567 A1 process critical=power(62%) energy=100
t=6598 A1 deposit critical=power(62%) energy=100
t=6646 A0 noop critical=power(61%) energy=90
t=6657 A0 process critical=power(61%) energy=92
t=6688 A0 deposit critical=power(60%) energy=96
t=6698 A0 process critical=power(66%) energy=98
t=6735 A0 deposit critical=power(66%) energy=100
t=6746 A0 process critical=power(67%) energy=100
t=6788 A0 deposit critical=power(67%) energy=100
t=6797 A0 process critical=power(69%) energy=100
t=6809 A1 gather critical=power(68%) energy=100
t=6834 A0 deposit critical=power(68%) energy=100
t=6835 A1 gather critical=power(70%) energy=100
t=6854 A1 gather critical=power(70%) energy=99
t=6879 A1 gather critical=power(69%) energy=99
t=7033 A0 gather critical=power(67%) energy=100
t=7051 A0 gather critical=power(66%) energy=100
t=7074 A0 gather critical=power(66%) energy=99
t=7091 A0 gather critical=power(66%) energy=99
t=7129 A1 noop critical=power(65%) energy=90
t=7130 A1 process critical=power(65%) energy=90
t=7162 A1 deposit critical=power(65%) energy=94
t=7165 A1 process critical=power(66%) energy=95
t=7203 A1 deposit critical=power(66%) energy=100
t=7218 A1 process critical=thermal(67%) energy=100
t=7250 A1 deposit critical=power(67%) energy=100
t=7263 A1 process critical=thermal(67%) energy=100
t=7295 A1 deposit critical=thermal(67%) energy=100
t=7339 A0 noop critical=thermal(66%) energy=91
t=7345 A0 process critical=thermal(66%) energy=92
t=7380 A0 deposit critical=thermal(66%) energy=97
t=7388 A0 process critical=thermal(66%) energy=98
t=7422 A0 deposit critical=thermal(65%) energy=100
t=7433 A0 process critical=thermal(65%) energy=100
t=7468 A1 gather critical=thermal(65%) energy=100
t=7471 A0 deposit critical=thermal(65%) energy=100
t=7478 A0 process critical=thermal(65%) energy=100
t=7495 A1 gather critical=thermal(65%) energy=99
t=7512 A0 deposit critical=thermal(65%) energy=100
t=7521 A1 gather critical=thermal(64%) energy=98
t=7539 A1 gather critical=thermal(64%) energy=97
t=7699 A0 gather critical=thermal(63%) energy=100
t=7721 A0 gather critical=thermal(62%) energy=99
t=7742 A0 gather critical=thermal(62%) energy=98
t=7762 A1 noop critical=thermal(62%) energy=92
t=7772 A0 gather critical=thermal(62%) energy=97
t=7779 A1 process critical=thermal(62%) energy=94
t=7818 A1 deposit critical=thermal(61%) energy=99
t=7831 A1 process critical=thermal(63%) energy=100
t=7863 A1 deposit critical=thermal(63%) energy=100
t=7864 A1 process critical=thermal(65%) energy=100
t=7896 A1 deposit critical=thermal(65%) energy=100
t=7903 A1 process critical=thermal(67%) energy=100
t=7950 A1 deposit critical=thermal(66%) energy=100
t=7985 A0 noop critical=power(67%) energy=91
t=7995 A0 process critical=power(67%) energy=92
t=8028 A0 deposit critical=power(66%) energy=96
t=8037 A0 process critical=power(66%) energy=98
t=8073 A0 deposit critical=power(66%) energy=100
t=8083 A0 process critical=power(65%) energy=100
t=8115 A0 deposit critical=power(65%) energy=100
t=8123 A0 process critical=power(65%) energy=100
t=8155 A0 deposit critical=power(64%) energy=100
t=8223 A1 gather critical=power(63%) energy=100
t=8243 A1 gather critical=power(63%) energy=99
t=8262 A1 gather critical=power(62%) energy=99
t=8279 A1 gather critical=power(62%) energy=98
t=8366 A0 gather critical=power(61%) energy=100
t=8602 A0 noop critical=power(57%) energy=90
t=8610 A0 process critical=power(57%) energy=92
t=8644 A0 deposit critical=power(56%) energy=96
t=8653 A1 noop critical=power(62%) energy=90
t=8661 A1 process critical=power(62%) energy=92
t=8693 A1 deposit critical=power(61%) energy=96
t=8704 A1 process critical=power(61%) energy=97
t=8735 A1 deposit critical=power(61%) energy=100
t=8742 A1 process critical=power(61%) energy=100
t=8778 A1 deposit critical=power(60%) energy=100
t=8786 A1 process critical=power(60%) energy=100
t=8821 A1 deposit critical=power(59%) energy=100
t=8840 A0 gather critical=power(59%) energy=100
t=8857 A0 gather critical=power(59%) energy=100
t=8877 A0 gather critical=power(58%) energy=99
t=8896 A0 gather critical=power(58%) energy=99
t=9022 A1 gather critical=power(56%) energy=100
t=9042 A1 gather critical=power(56%) energy=100
t=9065 A1 gather critical=power(55%) energy=99
t=9084 A1 gather critical=power(55%) energy=99
t=9138 A0 noop critical=power(54%) energy=90
t=9151 A0 process critical=power(54%) energy=92
t=9183 A0 deposit critical=power(53%) energy=96
t=9188 A0 process critical=power(55%) energy=97
t=9227 A0 deposit critical=power(55%) energy=100
t=9239 A0 process critical=power(56%) energy=100
t=9271 A0 deposit critical=power(56%) energy=100
t=9280 A0 process critical=power(58%) energy=100
t=9311 A0 deposit critical=power(57%) energy=100
t=9344 A1 noop critical=power(59%) energy=92
t=9357 A1 process critical=power(59%) energy=94
t=9396 A1 deposit critical=power(58%) energy=99
t=9404 A1 process critical=power(60%) energy=100
t=9443 A1 deposit critical=power(59%) energy=100
t=9444 A1 process critical=biofilter(61%) energy=100
t=9483 A1 deposit critical=biofilter(60%) energy=100
t=9498 A1 process critical=biofilter(60%) energy=100
t=9518 A0 gather critical=biofilter(60%) energy=100
t=9533 A1 deposit critical=biofilter(60%) energy=100
t=9543 A0 gather critical=biofilter(60%) energy=100
t=9563 A0 gather critical=biofilter(60%) energy=99
t=9581 A0 gather critical=biofilter(60%) energy=99
t=9822 A0 noop critical=biofilter(59%) energy=90
t=9832 A0 process critical=power(59%) energy=92
t=9843 A1 gather critical=power(59%) energy=100
t=9861 A1 gather critical=power(58%) energy=99
t=9871 A0 deposit critical=power(58%) energy=97
t=9880 A0 process critical=biofilter(59%) energy=98
t=9889 A1 gather critical=biofilter(59%) energy=99
t=9905 A1 gather critical=biofilter(58%) energy=98
t=9919 A0 deposit critical=biofilter(58%) energy=100
t=9936 A0 process critical=biofilter(58%) energy=100
t=9969 A0 deposit critical=biofilter(58%) energy=100
t=9973 A0 process critical=biofilter(58%) energy=100
t=10009 A0 deposit critical=biofilter(58%) energy=100
t=10291 A0 gather critical=biofilter(57%) energy=100
t=10305 A1 noop critical=biofilter(57%) energy=91
t=10312 A1 process critical=biofilter(57%) energy=92
t=10318 A0 gather critical=biofilter(57%) energy=99
t=10334 A0 gather critical=biofilter(56%) energy=99
t=10343 A1 deposit critical=biofilter(56%) energy=96
t=10349 A1 process critical=power(58%) energy=97
t=10358 A0 gather critical=power(58%) energy=98
t=10398 A1 deposit critical=power(57%) energy=100
t=10405 A1 process critical=power(57%) energy=100
t=10441 A1 deposit critical=power(57%) energy=100
t=10445 A1 process critical=power(57%) energy=100
t=10482 A1 deposit critical=power(56%) energy=100
t=10684 A1 gather critical=power(53%) energy=100
t=10743 A0 noop critical=power(52%) energy=92
t=10748 A0 process critical=power(52%) energy=93
t=10786 A0 deposit critical=power(51%) energy=98
t=10795 A0 process critical=power(51%) energy=99
t=10828 A0 deposit critical=power(50%) energy=100
t=10831 A0 process critical=power(50%) energy=100
t=10864 A0 deposit critical=power(50%) energy=100
t=10875 A0 process critical=power(50%) energy=100
t=10908 A0 deposit critical=power(49%) energy=100
t=10928 A1 noop critical=power(49%) energy=92
t=10941 A1 process critical=power(49%) energy=93
t=10975 A1 deposit critical=power(48%) energy=98
t=11110 A0 gather critical=power(50%) energy=100
t=11131 A0 gather critical=power(49%) energy=100
t=11160 A0 gather critical=power(49%) energy=99
t=11182 A1 gather critical=power(49%) energy=100
t=11196 A0 gather critical=power(48%) energy=99
t=11208 A1 gather critical=power(48%) energy=100
t=11232 A1 gather critical=power(48%) energy=99
t=11257 A1 gather critical=power(47%) energy=99
t=11445 A0 noop critical=power(44%) energy=90
t=11455 A0 process critical=power(44%) energy=92
t=11491 A0 deposit critical=power(44%) energy=96
t=11504 A1 noop critical=power(45%) energy=91
t=11513 A0 process critical=power(45%) energy=100
t=11529 A1 process critical=power(45%) energy=95
t=11554 A0 deposit critical=power(45%) energy=100
t=11564 A0 process critical=power(46%) energy=100
t=11565 A1 deposit critical=power(46%) energy=99
t=11571 A1 process critical=power(48%) energy=100
t=11606 A0 deposit critical=power(48%) energy=100
t=11612 A1 deposit critical=power(50%) energy=100
t=11624 A0 process critical=power(51%) energy=100
t=11630 A1 process critical=power(51%) energy=100
t=11660 A0 deposit critical=power(51%) energy=100
t=11661 A1 deposit critical=power(53%) energy=100
t=11672 A1 process critical=power(55%) energy=100
t=11715 A1 deposit critical=power(54%) energy=100
t=11857 A0 gather critical=power(54%) energy=100
t=11878 A0 gather critical=power(53%) energy=100
t=11919 A1 gather critical=power(53%) energy=100
t=11945 A1 gather critical=power(52%) energy=100
t=12120 A0 noop critical=power(49%) energy=91
t=12127 A0 process critical=power(49%) energy=92
t=12169 A0 deposit critical=power(48%) energy=98
t=12170 A0 process critical=power(52%) energy=98
t=12186 A1 noop critical=power(52%) energy=91
t=12190 A1 process critical=power(52%) energy=91
t=12206 A0 deposit critical=power(52%) energy=100
t=12221 A1 deposit critical=power(54%) energy=95
t=12225 A1 process critical=power(56%) energy=96
t=12268 A1 deposit critical=power(55%) energy=100
t=12407 A0 gather critical=power(55%) energy=100
t=12427 A0 gather critical=power(54%) energy=100
t=12448 A0 gather critical=power(54%) energy=99
t=12465 A0 gather critical=power(54%) energy=99
t=12473 A1 gather critical=power(53%) energy=100
t=12494 A1 gather critical=power(53%) energy=100
t=12517 A1 gather critical=power(53%) energy=99
t=12543 A1 gather critical=power(52%) energy=99
t=12714 A0 noop critical=power(49%) energy=91
t=12721 A0 process critical=power(49%) energy=92
t=12754 A0 deposit critical=power(49%) energy=97
t=12760 A0 process critical=power(51%) energy=98
t=12791 A1 noop critical=power(50%) energy=90
t=12794 A0 deposit critical=power(50%) energy=100
t=12802 A1 process critical=power(52%) energy=92
t=12808 A0 process critical=power(52%) energy=100
t=12837 A1 deposit critical=power(51%) energy=96
t=12843 A1 process critical=power(53%) energy=97
t=12847 A0 deposit critical=power(53%) energy=100
t=12848 A0 process critical=power(55%) energy=100
t=12884 A1 deposit critical=power(55%) energy=100
t=12896 A0 deposit critical=power(56%) energy=100
t=12905 A1 process critical=power(58%) energy=100
t=12947 A1 deposit critical=power(58%) energy=100
t=12952 A1 process critical=power(60%) energy=100
t=12993 A1 deposit critical=power(59%) energy=100
t=13112 A0 gather critical=power(59%) energy=100
t=13136 A0 gather critical=power(59%) energy=100
t=13156 A0 gather critical=power(58%) energy=99
t=13183 A0 gather critical=power(58%) energy=99
t=13204 A1 gather critical=power(57%) energy=100
t=13225 A1 gather critical=power(57%) energy=100
t=13443 A0 noop critical=power(54%) energy=92
t=13454 A0 process critical=power(53%) energy=93
t=13465 A1 noop critical=power(53%) energy=91
t=13478 A1 process critical=power(53%) energy=93
t=13489 A0 deposit critical=power(53%) energy=98
t=13494 A0 process critical=power(57%) energy=99
t=13512 A1 deposit critical=power(56%) energy=97
t=13520 A1 process critical=power(58%) energy=98
t=13532 A0 deposit critical=power(58%) energy=100
t=13542 A0 process critical=power(60%) energy=100
t=13551 A1 deposit critical=power(60%) energy=100
t=13579 A0 deposit critical=power(61%) energy=100
t=13585 A0 process critical=biofilter(62%) energy=100
t=13618 A0 deposit critical=biofilter(61%) energy=100
t=13833 A1 gather critical=thermal(59%) energy=100
t=13850 A1 gather critical=thermal(59%) energy=99
t=13873 A1 gather critical=thermal(59%) energy=99
t=13896 A1 gather critical=thermal(59%) energy=98
t=13906 A0 gather critical=thermal(59%) energy=100
t=13923 A0 gather critical=thermal(58%) energy=99
t=13947 A0 gather critical=thermal(58%) energy=99
t=13970 A0 gather critical=thermal(58%) energy=98
t=14272 A1 noop critical=power(54%) energy=91
t=14283 A1 process critical=power(54%) energy=92
t=14316 A1 deposit critical=power(53%) energy=97
t=14320 A1 process critical=power(53%) energy=97
t=14345 A0 noop critical=power(53%) energy=91
t=14349 A0 process critical=power(53%) energy=92
t=14360 A1 deposit critical=power(52%) energy=100
t=14370 A1 process critical=power(52%) energy=100
t=14389 A0 deposit critical=power(52%) energy=97
t=14402 A0 process critical=power(52%) energy=99
t=14414 A1 deposit critical=power(52%) energy=100
t=14417 A1 process critical=power(52%) energy=100
t=14440 A0 deposit critical=power(51%) energy=100
t=14446 A0 process critical=power(51%) energy=100
t=14452 A1 deposit critical=power(51%) energy=100
t=14485 A0 deposit critical=power(50%) energy=100
t=14499 A0 process critical=power(50%) energy=100
t=14532 A0 deposit critical=power(50%) energy=100
t=14661 A1 gather critical=power(48%) energy=100
t=14681 A1 gather critical=power(47%) energy=100
t=14700 A1 gather critical=power(47%) energy=99
t=14720 A1 gather critical=power(47%) energy=99
t=14735 A0 gather critical=power(46%) energy=100
t=14755 A0 gather critical=power(46%) energy=100
t=14777 A0 gather critical=power(46%) energy=99
t=14797 A0 gather critical=power(45%) energy=99
t=14974 A1 noop critical=power(42%) energy=91
t=14980 A1 process critical=power(42%) energy=91
t=15018 A1 deposit critical=power(42%) energy=96
t=15033 A1 process critical=power(47%) energy=99
t=15053 A0 noop critical=power(47%) energy=91
t=15063 A0 process critical=power(47%) energy=92
t=15074 A1 deposit critical=power(47%) energy=100
t=15086 A1 process critical=power(49%) energy=100
t=15095 A0 deposit critical=power(48%) energy=96
t=15098 A0 process critical=power(50%) energy=97
t=15118 A1 deposit critical=power(50%) energy=100
t=15124 A1 process critical=power(52%) energy=100
t=15130 A0 deposit critical=power(52%) energy=100
t=15135 A0 process critical=power(54%) energy=100
t=15158 A1 deposit critical=power(53%) energy=100
t=15170 A0 deposit critical=biofilter(54%) energy=100
t=15178 A0 process critical=biofilter(54%) energy=100
t=15213 A0 deposit critical=biofilter(54%) energy=100
t=15439 A1 gather critical=biofilter(53%) energy=100
t=15459 A1 gather critical=biofilter(53%) energy=99
t=15483 A1 gather critical=biofilter(53%) energy=99
t=15492 A0 gather critical=biofilter(53%) energy=100
t=15499 A1 gather critical=biofilter(53%) energy=98
t=15516 A0 gather critical=biofilter(53%) energy=99
t=15532 A0 gather critical=biofilter(53%) energy=99
t=15553 A0 gather critical=biofilter(52%) energy=98
t=15871 A1 noop critical=power(48%) energy=91
t=15879 A1 process critical=power(48%) energy=92
t=15925 A0 noop critical=power(47%) energy=90
t=15932 A1 deposit critical=power(47%) energy=99
t=15942 A0 process critical=power(47%) energy=93
t=15952 A1 process critical=power(46%) energy=100
t=15984 A0 deposit critical=power(46%) energy=98
t=16000 A1 deposit critical=power(46%) energy=100
t=16005 A0 process critical=power(46%) energy=100
t=16011 A1 process critical=power(45%) energy=100
t=16045 A0 deposit critical=power(45%) energy=100
t=16058 A1 deposit critical=power(45%) energy=100
t=16071 A0 process critical=power(44%) energy=100
t=16078 A1 process critical=power(44%) energy=100
t=16108 A0 deposit critical=power(44%) energy=100
t=16118 A1 deposit critical=power(44%) energy=100
t=16126 A0 process critical=power(44%) energy=100
t=16163 A0 deposit critical=power(43%) energy=100
t=16327 A1 gather critical=power(40%) energy=100
t=16347 A1 gather critical=power(40%) energy=100
t=16365 A0 gather critical=power(40%) energy=100
t=16372 A1 gather critical=power(39%) energy=99
t=16383 A0 gather critical=power(39%) energy=100
t=16404 A0 gather critical=power(39%) energy=99
t=16425 A0 gather critical=power(39%) energy=99
t=16619 A1 noop critical=power(35%) energy=91
t=16627 A1 process critical=power(35%) energy=92
t=16661 A1 deposit critical=power(35%) energy=97
t=16666 A1 process critical=power(41%) energy=98
t=16672 A0 noop critical=power(41%) energy=91
t=16680 A0 process critical=power(40%) energy=92
t=16698 A1 deposit critical=power(40%) energy=100
t=16701 A1 process critical=power(42%) energy=100
t=16715 A0 deposit critical=power(42%) energy=96
t=16722 A0 process critical=power(44%) energy=98
t=16734 A1 deposit critical=power(44%) energy=100
t=16756 A0 deposit critical=power(45%) energy=100
t=16760 A0 process critical=power(47%) energy=100
t=16798 A0 deposit critical=power(47%) energy=100
t=16809 A0 process critical=power(48%) energy=100
t=16840 A0 deposit critical=power(48%) energy=100
t=16934 A1 gather critical=power(48%) energy=100
t=16962 A1 gather critical=power(48%) energy=100
t=16982 A1 gather critical=power(47%) energy=99
t=17000 A1 gather critical=power(47%) energy=99
t=17043 A0 gather critical=power(46%) energy=100
t=17064 A0 gather critical=power(46%) energy=100
t=17087 A0 gather critical=power(46%) energy=99
t=17251 A1 noop critical=power(43%) energy=91
t=17253 A1 process critical=power(43%) energy=91
t=17286 A1 deposit critical=power(43%) energy=96
t=17294 A1 process critical=power(44%) energy=97
t=17329 A0 noop critical=power(44%) energy=91
t=17340 A1 deposit critical=power(44%) energy=100
t=17346 A0 process critical=power(46%) energy=93
t=17353 A1 process critical=power(45%) energy=100
t=17381 A0 deposit critical=power(45%) energy=98
t=17387 A0 process critical=power(47%) energy=99
t=17399 A1 deposit critical=power(47%) energy=100
t=17409 A1 process critical=power(48%) energy=100
t=17423 A0 deposit critical=power(48%) energy=100
t=17428 A0 process critical=power(50%) energy=100
t=17444 A1 deposit critical=power(50%) energy=100
t=17459 A0 deposit critical=power(52%) energy=100
t=17655 A1 gather critical=power(50%) energy=100
t=17665 A0 gather critical=power(50%) energy=100
t=17673 A1 gather critical=power(50%) energy=100
t=17694 A1 gather critical=power(50%) energy=99
t=17713 A1 gather critical=power(50%) energy=99
t=17904 A0 noop critical=power(46%) energy=91
t=17911 A0 process critical=power(46%) energy=92
t=17946 A0 deposit critical=power(46%) energy=96
t=17957 A1 noop critical=power(48%) energy=91
t=17969 A1 process critical=power(47%) energy=92
