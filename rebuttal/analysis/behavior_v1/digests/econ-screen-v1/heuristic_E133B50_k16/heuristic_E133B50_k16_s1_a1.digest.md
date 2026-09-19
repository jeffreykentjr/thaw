## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k16/s1_a1 controller=heuristic condition=heuristic_E133B50_k16 config=econ_m133_b50_1x arm=k16 K=16 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=28.12 cv=0.99 dispatches=641 log_steps=552 deposits(bin)=168
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9168 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=36 P=21 B=15 (OBS t=2010) I=100.0
t=3600 20% T=28 P=20 B=28 (OBS t=3504) I=100.0
t=5400 30% T=23 P=28 B=39 (OBS t=5510) I=100.0
t=7200 40% T=24 P=30 B=36 (OBS t=7002) I=100.0
t=9000 50% T=24 P=21 B=31 (OBS t=9018) I=100.0
t=10800 60% T=20 P=18 B=27 (OBS t=11013) I=100.0
t=12600 70% T=16 P=18 B=23 (OBS t=12521) I=100.0
t=14400 80% T=14 P=12 B=19 (OBS t=14511) I=100.0
t=16200 90% T=15 P=10 B=15 (OBS t=16003) I=100.0
t=18000 100% T=13 P=9 B=11 (OBS t=18025) I=100.0
t=2966 power first <= 25% (controller critical= readout)
t=14852 thermal first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-845 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 153t in 4 spans
t=845-1856 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 150t in 4 spans
t=1856-2946 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 245t in 5 spans
t=2946-3741 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 76t in 2 spans
t=3741-4527 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 176t in 4 spans
t=4527-5511 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 137t in 4 spans
t=5511-6253 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 35t in 1 spans
t=6253-6870 A0.C8 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 69t in 2 spans
t=6870-7558 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 102t in 3 spans
t=7558-8178 A0.C10 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 28t in 1 spans
t=8178-8708 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8708-9279 A0.C12 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 92t in 3 spans
t=9279-10128 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 123t in 3 spans
t=10128-10866 A0.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 93t in 3 spans
t=10866-11681 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 144t in 3 spans
t=11681-12476 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 76t in 2 spans
t=12476-13258 A0.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 78t in 2 spans
t=13258-14123 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 115t in 3 spans
t=14123-14932 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 126t in 4 spans
t=14932-15639 A0.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 98t in 3 spans
t=15639-16481 A0.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 118t in 3 spans
t=16481-17204 A0.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 131t in 3 spans
t=17204-18002 A0.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 97t in 3 spans
t=0-18000 A0 SUMMARY cycles=23 gathers/trip={1: 1, 2: 2, 3: 1, 4: 19} zone_lanes={'T': 34, 'B/T': 12, 'P': 38} mean_cycle=782t idle=2462t (13.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 84, 'noop': 23, 'process': 84, 'deposit': 84}
t=47-873 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 173t in 4 spans
t=873-1663 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 90t in 2 spans
t=1663-2664 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 143t in 4 spans
t=2664-3490 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 103t in 3 spans
t=3490-4342 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 118t in 2 spans
t=4342-5344 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 98t in 3 spans
t=5344-6118 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 87t in 2 spans
t=6118-6961 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 150t in 3 spans
t=6961-7733 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 164t in 4 spans
t=7733-8375 A1.C10 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 69t in 2 spans
t=8375-8894 A1.C11 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 36t in 1 spans
t=8894-9785 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 200t in 4 spans
t=9785-10648 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 124t in 3 spans
t=10648-11377 A1.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 64t in 2 spans
t=11377-12225 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 74t in 2 spans
t=12225-13054 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 124t in 3 spans
t=13054-13788 A1.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 87t in 2 spans
t=13788-14629 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 61t in 2 spans
t=14629-15355 A1.C19 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 78t in 2 spans
t=15355-16255 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 184t in 4 spans
t=16255-17067 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 118t in 3 spans
t=17067-17796 A1.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 122t in 3 spans
t=17796-18002 A1.C23 Z0>Z3 150t | gather x1 Z3(P)
t=0-18000 A1 SUMMARY cycles=23 gathers/trip={1: 1, 2: 2, 4: 20} zone_lanes={'T': 30, 'P': 47, 'B/T': 8} mean_cycle=781t idle=2494t (13.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 85, 'noop': 22, 'process': 84, 'deposit': 84}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18002 E.2 end of metrics log outcome=win
t=17745-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17745 A0 process critical=power(13%) energy=95
t=17772 A1 deposit critical=power(13%) energy=100
t=17799 A0 deposit critical=power(12%) energy=100
t=17816 A0 process critical=power(16%) energy=100
t=17862 A0 deposit critical=power(15%) energy=100
t=17876 A0 process critical=power(17%) energy=100
t=17908 A0 deposit critical=power(16%) energy=100
t=17932 A0 process critical=power(18%) energy=100
t=17972 A1 gather critical=power(17%) energy=100
t=17996 A0 deposit critical=power(17%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=53 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 15} bin_action_starts=41 | per-agent A0:26 A1:27
t=1800-3600 log_steps=50 {'deposit': 15, 'gather': 16, 'noop': 4, 'process': 15} bin_action_starts=39 | per-agent A0:24 A1:26
t=3600-5400 log_steps=52 {'deposit': 16, 'process': 16, 'gather': 16, 'noop': 4} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=56 {'deposit': 16, 'process': 15, 'gather': 21, 'noop': 4} bin_action_starts=46 | per-agent A0:27 A1:29
t=7200-9000 log_steps=49 {'gather': 11, 'noop': 6, 'process': 16, 'deposit': 16} bin_action_starts=39 | per-agent A0:25 A1:24
t=9000-10800 log_steps=57 {'gather': 17, 'noop': 5, 'process': 18, 'deposit': 17} bin_action_starts=43 | per-agent A0:30 A1:27
t=10800-12600 log_steps=56 {'deposit': 17, 'gather': 19, 'noop': 4, 'process': 16} bin_action_starts=45 | per-agent A0:27 A1:29
t=12600-14400 log_steps=57 {'gather': 20, 'noop': 5, 'process': 16, 'deposit': 16} bin_action_starts=44 | per-agent A0:30 A1:27
t=14400-16200 log_steps=60 {'process': 20, 'deposit': 19, 'noop': 5, 'gather': 16} bin_action_starts=45 | per-agent A0:27 A1:33
t=16200-18000 log_steps=62 {'deposit': 21, 'process': 20, 'gather': 17, 'noop': 4} bin_action_starts=46 | per-agent A0:34 A1:28
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:2 2000:1 3000:2 4000:1 5000:1 6000:2 7000:1 8000:2 10000:4 12000:1 13000:1 14000:3 15000:1 16000:5 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 37/169

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=27 A1 move_to critical=thermal(40%) energy=100
t=173 A0 gather critical=thermal(38%) energy=100
t=198 A1 gather critical=thermal(38%) energy=100
t=213 A0 gather critical=thermal(38%) energy=99
t=217 A1 gather critical=thermal(38%) energy=99
t=237 A0 gather critical=thermal(38%) energy=98
t=256 A1 gather critical=thermal(37%) energy=98
t=291 A0 gather critical=thermal(37%) energy=97
t=309 A1 gather critical=thermal(37%) energy=97
t=529 A0 noop critical=thermal(35%) energy=92
t=551 A1 noop critical=thermal(34%) energy=91
t=569 A0 process critical=thermal(34%) energy=98
t=594 A1 process critical=thermal(34%) energy=97
t=610 A0 deposit critical=thermal(34%) energy=100
t=628 A0 process critical=biofilter(37%) energy=100
t=649 A1 deposit critical=biofilter(37%) energy=100
t=656 A1 process critical=biofilter(37%) energy=100
t=669 A0 deposit critical=biofilter(37%) energy=100
t=681 A0 process critical=biofilter(37%) energy=100
t=713 A1 deposit critical=biofilter(37%) energy=100
t=728 A0 deposit critical=biofilter(37%) energy=100
t=749 A1 process critical=biofilter(37%) energy=100
t=770 A0 process critical=biofilter(36%) energy=100
t=784 A1 deposit critical=biofilter(36%) energy=100
t=788 A1 process critical=biofilter(36%) energy=100
t=812 A0 deposit critical=biofilter(36%) energy=100
t=847 A1 deposit critical=biofilter(36%) energy=100
t=1056 A1 gather critical=power(33%) energy=100
t=1074 A1 gather critical=power(32%) energy=100
t=1106 A0 gather critical=power(32%) energy=100
t=1108 A1 gather critical=power(32%) energy=99
t=1123 A0 gather critical=power(32%) energy=99
t=1131 A1 gather critical=power(31%) energy=99
t=1146 A0 gather critical=power(31%) energy=99
t=1176 A0 gather critical=power(31%) energy=98
t=1391 A1 noop critical=power(27%) energy=91
t=1403 A1 process critical=power(27%) energy=93
t=1444 A1 deposit critical=power(26%) energy=98
t=1461 A1 process critical=power(32%) energy=100
t=1496 A1 deposit critical=power(31%) energy=100
t=1498 A1 process critical=biofilter(33%) energy=100
t=1531 A1 deposit critical=biofilter(33%) energy=100
t=1551 A1 process critical=biofilter(33%) energy=100
t=1558 A0 noop critical=biofilter(33%) energy=90
t=1566 A0 process critical=biofilter(33%) energy=92
t=1610 A1 deposit critical=biofilter(33%) energy=100
t=1632 A0 deposit critical=biofilter(32%) energy=100
t=1657 A0 process critical=biofilter(32%) energy=100
t=1691 A0 deposit critical=biofilter(32%) energy=100
t=1713 A0 process critical=biofilter(32%) energy=100
t=1750 A0 deposit critical=biofilter(32%) energy=100
t=1772 A0 process critical=biofilter(32%) energy=100
t=1810 A0 deposit critical=biofilter(32%) energy=100
t=1934 A1 gather critical=biofilter(31%) energy=100
t=1961 A1 gather critical=biofilter(31%) energy=99
t=1978 A1 gather critical=biofilter(31%) energy=99
t=1994 A1 gather critical=biofilter(31%) energy=98
t=2122 A0 gather critical=biofilter(30%) energy=100
t=2146 A0 gather critical=biofilter(30%) energy=99
t=2165 A0 gather critical=biofilter(30%) energy=99
t=2187 A0 gather critical=biofilter(30%) energy=98
t=2370 A1 noop critical=biofilter(29%) energy=92
t=2381 A1 process critical=biofilter(29%) energy=94
t=2426 A1 deposit critical=biofilter(29%) energy=100
t=2442 A1 process critical=biofilter(33%) energy=100
t=2492 A1 deposit critical=biofilter(33%) energy=100
t=2515 A1 process critical=power(33%) energy=100
t=2554 A1 deposit critical=power(32%) energy=100
t=2561 A0 noop critical=power(32%) energy=91
t=2581 A1 process critical=power(32%) energy=100
t=2618 A0 process critical=power(31%) energy=99
t=2637 A1 deposit critical=power(31%) energy=100
t=2662 A0 deposit critical=power(30%) energy=100
t=2689 A0 process critical=power(30%) energy=100
t=2730 A0 deposit critical=power(29%) energy=100
t=2756 A0 process critical=power(29%) energy=100
t=2796 A0 deposit critical=power(28%) energy=100
t=2828 A0 process critical=power(28%) energy=100
t=2841 A1 gather critical=power(27%) energy=100
t=2883 A0 deposit critical=power(27%) energy=100
t=2892 A1 gather critical=power(27%) energy=100
t=2942 A1 gather critical=power(26%) energy=99
t=2966 A1 gather critical=power(25%) energy=99
t=3119 A0 gather critical=power(23%) energy=100
t=3151 A0 gather critical=power(22%) energy=100
t=3170 A0 gather critical=power(22%) energy=99
t=3198 A0 gather critical=power(22%) energy=99
t=3209 A1 noop critical=power(21%) energy=90
t=3227 A1 process critical=power(21%) energy=93
t=3275 A1 deposit critical=power(20%) energy=99
t=3288 A1 process critical=power(26%) energy=100
t=3322 A1 deposit critical=power(26%) energy=100
t=3352 A1 process critical=power(31%) energy=100
t=3384 A1 deposit critical=power(31%) energy=100
t=3402 A1 process critical=power(36%) energy=100
t=3455 A1 deposit critical=power(35%) energy=100
t=3483 A0 noop critical=power(41%) energy=91
t=3504 A0 process critical=power(41%) energy=94
t=3538 A0 deposit critical=power(40%) energy=99
t=3551 A0 process critical=power(46%) energy=100
t=3584 A0 deposit critical=power(45%) energy=100
t=3585 A0 process critical=power(51%) energy=100
t=3620 A0 deposit critical=power(51%) energy=100
t=3649 A0 process critical=biofilter(55%) energy=100
t=3669 A1 gather critical=biofilter(55%) energy=100
t=3687 A0 deposit critical=biofilter(55%) energy=100
t=3708 A1 gather critical=thermal(55%) energy=100
t=3738 A1 gather critical=thermal(55%) energy=99
t=3763 A1 gather critical=thermal(54%) energy=99
t=3904 A0 gather critical=thermal(53%) energy=100
t=3928 A0 gather critical=thermal(53%) energy=99
t=3946 A0 gather critical=thermal(53%) energy=98
t=3963 A0 gather critical=thermal(52%) energy=97
t=4016 A1 noop critical=thermal(52%) energy=91
t=4036 A1 process critical=thermal(52%) energy=94
t=4072 A1 deposit critical=thermal(51%) energy=99
t=4090 A1 process critical=thermal(51%) energy=100
t=4123 A1 deposit critical=thermal(51%) energy=100
t=4144 A1 process critical=thermal(51%) energy=100
t=4187 A0 noop critical=thermal(50%) energy=90
t=4196 A1 deposit critical=thermal(50%) energy=100
t=4220 A0 process critical=thermal(50%) energy=95
t=4232 A1 process critical=thermal(50%) energy=100
t=4276 A0 deposit critical=thermal(49%) energy=100
t=4293 A1 deposit critical=biofilter(52%) energy=100
t=4308 A0 process critical=biofilter(52%) energy=100
t=4363 A0 deposit critical=biofilter(52%) energy=100
t=4390 A0 process critical=biofilter(52%) energy=100
t=4429 A0 deposit critical=biofilter(52%) energy=100
t=4453 A0 process critical=biofilter(52%) energy=100
t=4488 A0 deposit critical=biofilter(51%) energy=100
t=4610 A1 gather critical=biofilter(51%) energy=100
t=4642 A1 gather critical=biofilter(51%) energy=99
t=4664 A1 gather critical=biofilter(51%) energy=99
t=4692 A1 gather critical=biofilter(50%) energy=98
t=4782 A0 gather critical=biofilter(50%) energy=100
t=4798 A0 gather critical=biofilter(50%) energy=99
t=4821 A0 gather critical=biofilter(50%) energy=99
t=4845 A0 gather critical=biofilter(50%) energy=98
t=5067 A1 noop critical=biofilter(49%) energy=91
t=5082 A1 process critical=biofilter(49%) energy=93
t=5122 A1 deposit critical=biofilter(48%) energy=98
t=5144 A1 process critical=thermal(51%) energy=100
t=5185 A1 deposit critical=thermal(50%) energy=100
t=5210 A1 process critical=thermal(50%) energy=100
t=5225 A0 noop critical=thermal(50%) energy=91
t=5234 A0 process critical=thermal(50%) energy=92
t=5241 A1 deposit critical=thermal(50%) energy=100
t=5264 A1 process critical=thermal(49%) energy=100
t=5277 A0 deposit critical=thermal(49%) energy=98
t=5291 A0 process critical=thermal(49%) energy=100
t=5314 A1 deposit critical=thermal(49%) energy=100
t=5354 A0 deposit critical=thermal(48%) energy=100
t=5375 A0 process critical=thermal(48%) energy=100
t=5423 A0 deposit critical=thermal(48%) energy=100
t=5430 A0 process critical=thermal(48%) energy=100
t=5475 A0 deposit critical=thermal(47%) energy=100
t=5510 A1 gather critical=thermal(47%) energy=100
t=5538 A1 gather critical=thermal(47%) energy=99
t=5564 A1 gather critical=thermal(46%) energy=98
t=5585 A1 gather critical=thermal(46%) energy=97
t=5666 A0 gather critical=thermal(45%) energy=100
t=5690 A0 gather critical=thermal(45%) energy=99
t=5707 A0 gather critical=thermal(45%) energy=98
t=5741 A0 gather critical=thermal(45%) energy=97
t=5829 A1 noop critical=thermal(44%) energy=91
t=5851 A1 process critical=thermal(43%) energy=95
t=5886 A1 deposit critical=thermal(43%) energy=99
t=5905 A1 process critical=thermal(45%) energy=100
t=5936 A1 deposit critical=thermal(45%) energy=100
t=5951 A1 process critical=thermal(46%) energy=100
t=5992 A0 noop critical=thermal(46%) energy=93
t=6014 A1 deposit critical=thermal(46%) energy=100
t=6015 A0 process critical=power(47%) energy=97
t=6038 A1 process critical=power(47%) energy=100
t=6057 A0 deposit critical=power(47%) energy=100
t=6068 A0 process critical=power(46%) energy=100
t=6080 A1 deposit critical=power(46%) energy=100
t=6111 A0 deposit critical=power(46%) energy=100
t=6115 A0 process critical=power(46%) energy=100
t=6150 A0 deposit critical=power(45%) energy=100
t=6180 A0 process critical=power(45%) energy=100
t=6212 A0 deposit critical=power(44%) energy=100
t=6306 A1 gather critical=power(43%) energy=100
t=6326 A1 gather critical=power(42%) energy=100
t=6354 A1 gather critical=power(42%) energy=99
t=6386 A1 gather critical=power(41%) energy=99
t=6426 A0 gather critical=power(41%) energy=100
t=6446 A0 gather critical=power(40%) energy=100
t=6642 A1 noop critical=power(37%) energy=92
t=6649 A1 process critical=power(37%) energy=93
t=6701 A0 noop critical=power(36%) energy=93
t=6707 A1 deposit critical=power(36%) energy=100
t=6721 A0 process critical=power(42%) energy=96
t=6748 A1 process critical=power(41%) energy=100
t=6767 A0 deposit critical=power(41%) energy=100
t=6784 A0 process critical=power(43%) energy=100
t=6785 A1 deposit critical=power(43%) energy=100
t=6800 A1 process critical=power(48%) energy=100
t=6823 A0 deposit critical=power(48%) energy=100
t=6871 A1 deposit critical=thermal(49%) energy=100
t=6882 A1 process critical=thermal(49%) energy=100
t=6926 A1 deposit critical=thermal(49%) energy=100
t=7015 A0 gather critical=thermal(48%) energy=100
t=7034 A0 gather critical=thermal(48%) energy=99
t=7055 A0 gather critical=thermal(47%) energy=98
t=7073 A0 gather critical=thermal(47%) energy=97
t=7115 A1 gather critical=thermal(47%) energy=100
t=7139 A1 gather critical=thermal(47%) energy=99
t=7177 A1 gather critical=thermal(46%) energy=98
t=7200 A1 gather critical=thermal(46%) energy=97
t=7307 A0 noop critical=thermal(45%) energy=92
t=7312 A0 process critical=thermal(45%) energy=93
t=7360 A0 deposit critical=thermal(44%) energy=99
t=7380 A0 process critical=thermal(46%) energy=100
t=7413 A0 deposit critical=thermal(46%) energy=100
t=7414 A0 process critical=thermal(48%) energy=100
t=7423 A1 noop critical=thermal(48%) energy=90
t=7429 A1 process critical=thermal(48%) energy=91
t=7452 A0 deposit critical=thermal(47%) energy=100
t=7476 A0 process critical=thermal(49%) energy=100
t=7491 A1 deposit critical=thermal(49%) energy=100
t=7510 A1 process critical=power(51%) energy=100
t=7518 A0 deposit critical=power(51%) energy=100
t=7560 A1 deposit critical=power(50%) energy=100
t=7588 A1 process critical=power(50%) energy=100
t=7636 A1 deposit critical=power(49%) energy=100
t=7651 A1 process critical=power(49%) energy=100
t=7692 A1 deposit critical=power(48%) energy=100
t=7729 A0 gather critical=power(47%) energy=100
t=7758 A0 gather critical=power(47%) energy=100
t=7779 A0 gather critical=power(46%) energy=99
t=7912 A1 gather critical=power(44%) energy=100
t=7953 A1 gather critical=power(44%) energy=100
t=8017 A0 noop critical=power(43%) energy=90
t=8019 A0 process critical=power(42%) energy=90
t=8059 A0 deposit critical=power(42%) energy=96
t=8060 A0 process critical=power(48%) energy=96
t=8094 A0 deposit critical=power(47%) energy=100
t=8100 A0 process critical=power(49%) energy=100
t=8131 A0 deposit critical=power(49%) energy=100
t=8209 A1 noop critical=power(49%) energy=93
t=8234 A1 process critical=power(49%) energy=97
t=8285 A1 deposit critical=power(48%) energy=100
t=8308 A1 process critical=power(50%) energy=100
t=8339 A1 deposit critical=power(49%) energy=100
t=8371 A0 gather critical=thermal(50%) energy=100
t=8527 A1 gather critical=power(48%) energy=100
t=8549 A1 gather critical=power(48%) energy=99
t=8628 A0 noop critical=power(47%) energy=93
t=8643 A0 process critical=power(46%) energy=96
t=8687 A0 deposit critical=power(46%) energy=100
t=8757 A1 noop critical=power(46%) energy=91
t=8774 A1 process critical=power(46%) energy=94
t=8805 A1 deposit critical=power(46%) energy=98
t=8808 A1 process critical=power(46%) energy=98
t=8847 A1 deposit critical=power(45%) energy=100
t=8882 A0 gather critical=power(44%) energy=100
t=8902 A0 gather critical=power(44%) energy=99
t=9082 A1 gather critical=power(41%) energy=100
t=9107 A0 noop critical=power(41%) energy=91
t=9122 A1 gather critical=power(40%) energy=100
t=9143 A0 process critical=power(40%) energy=96
t=9151 A1 gather critical=power(40%) energy=99
t=9182 A1 gather critical=power(39%) energy=99
t=9185 A0 deposit critical=power(39%) energy=100
t=9200 A0 process critical=power(39%) energy=100
t=9244 A0 deposit critical=power(38%) energy=100
t=9437 A1 noop critical=power(35%) energy=91
t=9445 A1 process critical=power(35%) energy=92
t=9460 A0 gather critical=power(35%) energy=100
t=9478 A1 deposit critical=power(35%) energy=96
t=9500 A0 gather critical=power(38%) energy=100
t=9526 A1 process critical=power(38%) energy=100
t=9539 A0 gather critical=power(38%) energy=99
t=9556 A0 gather critical=power(37%) energy=99
t=9583 A1 deposit critical=power(37%) energy=100
t=9626 A1 process critical=power(38%) energy=100
t=9677 A1 deposit critical=power(37%) energy=100
t=9698 A1 process critical=power(39%) energy=100
t=9729 A1 deposit critical=power(38%) energy=100
t=9830 A0 noop critical=power(39%) energy=91
t=9841 A0 process critical=power(39%) energy=92
t=9878 A0 deposit critical=power(38%) energy=97
t=9895 A0 process critical=power(40%) energy=100
t=9932 A0 deposit critical=power(39%) energy=100
t=9957 A0 process critical=power(41%) energy=100
t=9972 A1 gather critical=power(40%) energy=100
t=9999 A0 deposit critical=power(40%) energy=100
t=10008 A1 gather critical=power(42%) energy=100
t=10019 A0 process critical=power(42%) energy=100
t=10031 A1 gather critical=power(41%) energy=99
t=10058 A0 deposit critical=power(41%) energy=100
t=10082 A1 gather critical=thermal(41%) energy=99
t=10282 A0 gather critical=thermal(39%) energy=100
t=10299 A0 gather critical=thermal(39%) energy=99
t=10317 A0 gather critical=power(39%) energy=98
t=10341 A1 noop critical=power(38%) energy=90
t=10359 A0 gather critical=power(38%) energy=97
t=10371 A1 process critical=power(38%) energy=95
t=10414 A1 deposit critical=power(37%) energy=100
t=10422 A1 process critical=thermal(38%) energy=100
t=10476 A1 deposit critical=thermal(37%) energy=100
t=10500 A1 process critical=thermal(37%) energy=100
t=10544 A1 deposit critical=thermal(37%) energy=100
t=10552 A1 process critical=thermal(36%) energy=100
t=10587 A1 deposit critical=thermal(36%) energy=100
t=10608 A0 noop critical=thermal(36%) energy=92
t=10636 A0 process critical=thermal(36%) energy=96
t=10674 A0 deposit critical=thermal(35%) energy=100
t=10683 A0 process critical=thermal(37%) energy=100
t=10724 A0 deposit critical=thermal(37%) energy=100
t=10745 A0 process critical=thermal(39%) energy=100
t=10782 A0 deposit critical=thermal(38%) energy=100
t=10783 A0 process critical=power(39%) energy=100
t=10790 A1 gather critical=power(39%) energy=100
t=10819 A0 deposit critical=power(39%) energy=100
t=10835 A1 gather critical=power(38%) energy=99
t=10863 A1 gather critical=power(38%) energy=98
t=10901 A1 gather critical=power(37%) energy=97
t=11038 A0 gather critical=power(35%) energy=100
t=11058 A0 gather critical=power(35%) energy=100
t=11075 A0 gather critical=power(34%) energy=99
t=11092 A0 gather critical=power(34%) energy=99
t=11121 A1 noop critical=power(34%) energy=90
t=11159 A1 process critical=power(33%) energy=96
t=11199 A1 deposit critical=power(32%) energy=100
t=11201 A1 process critical=power(32%) energy=100
t=11237 A1 deposit critical=power(32%) energy=100
t=11248 A1 process critical=power(32%) energy=100
t=11281 A1 deposit critical=power(31%) energy=100
t=11304 A1 process critical=power(31%) energy=100
t=11344 A1 deposit critical=power(30%) energy=100
t=11373 A0 noop critical=power(29%) energy=91
t=11384 A0 process critical=power(29%) energy=93
t=11428 A0 deposit critical=power(29%) energy=99
t=11460 A0 process critical=power(32%) energy=100
t=11500 A0 deposit critical=power(31%) energy=100
t=11503 A0 process critical=power(33%) energy=100
t=11536 A0 deposit critical=power(33%) energy=100
t=11574 A0 process critical=power(34%) energy=100
t=11600 A1 gather critical=power(34%) energy=100
t=11631 A0 deposit critical=power(33%) energy=100
t=11657 A1 gather critical=power(35%) energy=100
t=11680 A1 gather critical=power(34%) energy=99
t=11697 A1 gather critical=power(34%) energy=99
t=11861 A0 gather critical=power(31%) energy=100
t=11878 A0 gather critical=power(31%) energy=100
t=11906 A0 gather critical=power(31%) energy=99
t=11938 A0 gather critical=power(30%) energy=99
t=11951 A1 noop critical=power(30%) energy=92
t=11975 A1 process critical=power(30%) energy=95
t=12008 A1 deposit critical=power(29%) energy=99
t=12017 A1 process critical=power(31%) energy=100
t=12069 A1 deposit critical=power(30%) energy=100
t=12091 A1 process critical=power(32%) energy=100
t=12129 A1 deposit critical=power(31%) energy=100
t=12145 A1 process critical=power(33%) energy=100
t=12183 A1 deposit critical=power(32%) energy=100
t=12225 A0 noop critical=power(34%) energy=91
t=12226 A0 process critical=power(33%) energy=91
t=12264 A0 deposit critical=power(33%) energy=96
t=12273 A0 process critical=power(35%) energy=98
t=12317 A0 deposit critical=power(34%) energy=100
t=12339 A0 process critical=thermal(35%) energy=100
t=12376 A0 deposit critical=thermal(34%) energy=100
t=12386 A0 process critical=thermal(34%) energy=100
t=12406 A1 gather critical=thermal(34%) energy=100
t=12428 A0 deposit critical=thermal(34%) energy=100
t=12440 A1 gather critical=thermal(34%) energy=100
t=12466 A1 gather critical=thermal(33%) energy=99
t=12491 A1 gather critical=thermal(33%) energy=99
t=12638 A0 gather critical=thermal(32%) energy=100
t=12660 A0 gather critical=thermal(31%) energy=99
t=12687 A0 gather critical=thermal(31%) energy=98
t=12717 A0 gather critical=thermal(31%) energy=97
t=12752 A1 noop critical=thermal(30%) energy=91
t=12813 A1 process critical=thermal(30%) energy=100
t=12867 A1 deposit critical=thermal(29%) energy=100
t=12874 A1 process critical=thermal(29%) energy=100
t=12927 A1 deposit critical=thermal(29%) energy=100
t=12936 A1 process critical=thermal(29%) energy=100
t=12981 A1 deposit critical=thermal(28%) energy=100
t=12982 A0 noop critical=thermal(28%) energy=90
t=12987 A1 process critical=thermal(28%) energy=100
t=13006 A0 process critical=thermal(28%) energy=94
t=13026 A1 deposit critical=thermal(28%) energy=100
t=13061 A0 deposit critical=thermal(27%) energy=100
t=13073 A0 process critical=thermal(29%) energy=100
t=13129 A0 deposit critical=thermal(29%) energy=100
t=13144 A0 process critical=thermal(31%) energy=100
t=13182 A0 deposit critical=thermal(30%) energy=100
t=13194 A0 process critical=thermal(32%) energy=100
t=13200 A1 gather critical=thermal(32%) energy=100
t=13220 A1 gather critical=thermal(32%) energy=99
t=13233 A0 deposit critical=thermal(32%) energy=100
t=13261 A1 gather critical=power(33%) energy=98
t=13280 A1 gather critical=power(32%) energy=97
t=13439 A0 gather critical=power(30%) energy=100
t=13469 A0 gather critical=power(29%) energy=100
t=13499 A1 noop critical=power(29%) energy=91
t=13523 A0 gather critical=power(28%) energy=99
t=13540 A1 process critical=power(28%) energy=97
t=13563 A0 gather critical=power(28%) energy=99
t=13581 A1 deposit critical=power(27%) energy=100
t=13616 A1 process critical=power(27%) energy=100
t=13657 A1 deposit critical=power(26%) energy=100
t=13668 A1 process critical=power(26%) energy=100
t=13704 A1 deposit critical=power(25%) energy=100
t=13715 A1 process critical=power(25%) energy=100
t=13752 A1 deposit critical=power(24%) energy=100
t=13840 A0 noop critical=power(23%) energy=90
t=13848 A0 process critical=power(23%) energy=92
t=13892 A0 deposit critical=power(22%) energy=98
t=13898 A0 process critical=power(26%) energy=98
t=13948 A0 deposit critical=power(25%) energy=100
t=13957 A0 process critical=power(27%) energy=100
t=13975 A1 gather critical=power(27%) energy=100
t=13997 A0 deposit critical=power(26%) energy=100
t=14013 A1 gather critical=power(28%) energy=100
t=14028 A0 process critical=power(28%) energy=100
t=14049 A1 gather critical=power(28%) energy=99
t=14070 A0 deposit critical=power(27%) energy=100
t=14096 A1 gather critical=power(29%) energy=99
t=14294 A0 gather critical=power(26%) energy=100
t=14325 A0 gather critical=power(25%) energy=100
t=14351 A0 gather critical=power(25%) energy=99
t=14380 A1 noop critical=power(24%) energy=94
t=14396 A0 gather critical=power(24%) energy=99
t=14405 A1 process critical=power(24%) energy=98
t=14446 A1 deposit critical=power(23%) energy=100
t=14471 A1 process critical=power(25%) energy=100
t=14511 A1 deposit critical=power(24%) energy=100
t=14516 A1 process critical=power(26%) energy=100
t=14548 A1 deposit critical=power(25%) energy=100
t=14567 A1 process critical=power(27%) energy=100
t=14600 A1 deposit critical=power(27%) energy=100
t=14655 A0 noop critical=thermal(27%) energy=92
t=14666 A0 process critical=thermal(27%) energy=93
t=14710 A0 deposit critical=power(27%) energy=99
t=14727 A0 process critical=thermal(27%) energy=100
t=14774 A1 gather critical=thermal(26%) energy=100
t=14784 A0 deposit critical=thermal(26%) energy=100
t=14796 A0 process critical=thermal(26%) energy=100
t=14818 A1 gather critical=thermal(26%) energy=99
t=14834 A0 deposit critical=thermal(26%) energy=100
t=14837 A1 gather critical=thermal(26%) energy=98
t=14852 A0 process critical=thermal(25%) energy=100
t=14865 A1 gather critical=thermal(25%) energy=97
t=14891 A0 deposit critical=thermal(25%) energy=100
t=15075 A0 gather critical=thermal(23%) energy=100
t=15094 A1 noop critical=thermal(23%) energy=90
t=15100 A0 gather critical=thermal(23%) energy=99
t=15124 A1 process critical=thermal(23%) energy=95
t=15142 A0 gather critical=thermal(23%) energy=98
t=15155 A1 deposit critical=thermal(22%) energy=99
t=15156 A1 process critical=thermal(24%) energy=99
t=15164 A0 gather critical=thermal(24%) energy=97
t=15214 A1 deposit critical=thermal(24%) energy=100
t=15234 A1 process critical=thermal(26%) energy=100
t=15270 A1 deposit critical=thermal(25%) energy=100
t=15284 A1 process critical=power(25%) energy=100
t=15333 A1 deposit critical=power(25%) energy=100
t=15378 A0 noop critical=power(24%) energy=90
t=15383 A0 process critical=power(24%) energy=91
t=15417 A0 deposit critical=power(23%) energy=96
t=15441 A0 process critical=power(23%) energy=99
t=15479 A0 deposit critical=power(22%) energy=100
t=15498 A0 process critical=power(22%) energy=100
t=15530 A1 gather critical=power(21%) energy=100
t=15543 A0 deposit critical=power(21%) energy=100
t=15546 A0 process critical=power(21%) energy=100
t=15573 A1 gather critical=power(21%) energy=100
t=15592 A0 deposit critical=power(20%) energy=100
t=15617 A1 gather critical=power(20%) energy=99
t=15643 A1 gather critical=power(19%) energy=99
t=15824 A0 gather critical=power(16%) energy=100
t=15859 A0 gather critical=power(16%) energy=100
t=15881 A0 gather critical=power(16%) energy=99
t=15907 A1 noop critical=power(15%) energy=92
t=15910 A0 gather critical=power(15%) energy=99
t=15931 A1 process critical=power(15%) energy=96
t=15975 A1 deposit critical=power(14%) energy=100
t=16003 A1 process critical=power(20%) energy=100
t=16052 A1 deposit critical=power(19%) energy=100
t=16078 A1 process critical=power(20%) energy=100
t=16123 A1 deposit critical=power(20%) energy=100
t=16146 A1 process critical=power(21%) energy=100
t=16188 A0 noop critical=power(21%) energy=92
t=16203 A1 deposit critical=power(20%) energy=100
t=16225 A0 process critical=power(22%) energy=97
t=16258 A0 deposit critical=power(21%) energy=100
t=16268 A0 process critical=power(23%) energy=100
t=16316 A0 deposit critical=power(22%) energy=100
t=16347 A0 process critical=power(24%) energy=100
t=16390 A0 deposit critical=power(23%) energy=100
t=16409 A0 process critical=power(25%) energy=100
t=16426 A1 gather critical=power(25%) energy=100
t=16448 A0 deposit critical=power(24%) energy=100
t=16449 A1 gather critical=thermal(26%) energy=100
t=16486 A1 gather critical=thermal(25%) energy=99
t=16520 A1 gather critical=thermal(25%) energy=99
t=16625 A0 gather critical=power(23%) energy=100
t=16650 A0 gather critical=power(23%) energy=99
t=16669 A0 gather critical=power(23%) energy=98
t=16695 A0 gather critical=power(22%) energy=97
t=16773 A1 noop critical=power(21%) energy=91
t=16799 A1 process critical=power(21%) energy=95
t=16839 A1 deposit critical=power(20%) energy=100
t=16845 A1 process critical=thermal(22%) energy=100
t=16881 A1 deposit critical=power(21%) energy=100
t=16895 A1 process critical=thermal(21%) energy=100
t=16911 A0 noop critical=thermal(21%) energy=90
t=16925 A0 process critical=thermal(21%) energy=92
t=16945 A1 deposit critical=thermal(21%) energy=100
t=16961 A1 process critical=thermal(20%) energy=100
t=16991 A0 deposit critical=thermal(20%) energy=100
t=17006 A1 deposit critical=thermal(22%) energy=100
t=17020 A0 process critical=thermal(22%) energy=100
t=17069 A0 deposit critical=thermal(21%) energy=100
t=17091 A0 process critical=thermal(23%) energy=100
t=17127 A0 deposit critical=thermal(23%) energy=100
t=17146 A0 process critical=power(23%) energy=100
t=17183 A0 deposit critical=power(22%) energy=100
t=17211 A1 gather critical=power(22%) energy=100
t=17234 A1 gather critical=power(21%) energy=99
t=17257 A1 gather critical=power(21%) energy=98
t=17281 A1 gather critical=power(21%) energy=97
t=17394 A0 gather critical=power(19%) energy=100
t=17415 A0 gather critical=power(18%) energy=100
t=17441 A0 gather critical=power(18%) energy=99
t=17463 A0 gather critical=power(18%) energy=99
t=17510 A1 noop critical=power(17%) energy=92
t=17525 A1 process critical=power(17%) energy=94
t=17570 A1 deposit critical=power(16%) energy=100
t=17594 A1 process critical=power(15%) energy=100
t=17633 A1 deposit critical=power(15%) energy=100
t=17659 A1 process critical=power(14%) energy=100
t=17706 A1 deposit critical=power(14%) energy=100
t=17727 A0 noop critical=power(13%) energy=92
t=17737 A1 process critical=power(13%) energy=100
t=17745 A0 process critical=power(13%) energy=95
t=17772 A1 deposit critical=power(13%) energy=100
t=17799 A0 deposit critical=power(12%) energy=100
t=17816 A0 process critical=power(16%) energy=100
t=17862 A0 deposit critical=power(15%) energy=100
t=17876 A0 process critical=power(17%) energy=100
t=17908 A0 deposit critical=power(16%) energy=100
t=17932 A0 process critical=power(18%) energy=100
t=17972 A1 gather critical=power(17%) energy=100
t=17996 A0 deposit critical=power(17%) energy=100
