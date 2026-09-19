## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k16/s1_a1 controller=heuristic condition=heuristic_L0_k16 config=level0_1x arm=k16 K=16 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=29.89 cv=1.41 dispatches=603 log_steps=521 deposits(bin)=159
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8762 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=44 P=13 B=21 (OBS t=2010) I=100.0
t=3600 20% T=39 P=27 B=18 (OBS t=3504) I=100.0
t=5400 30% T=31 P=39 B=33 (OBS t=5503) I=100.0
t=7200 40% T=36 P=30 B=44 (OBS t=7002) I=100.0
t=9000 50% T=36 P=40 B=40 (OBS t=9018) I=100.0
t=10800 60% T=39 P=36 B=37 (OBS t=11013) I=100.0
t=12600 70% T=39 P=34 B=42 (OBS t=12521) I=100.0
t=14400 80% T=40 P=41 B=39 (OBS t=14511) I=100.0
t=16200 90% T=34 P=35 B=48 (OBS t=16003) I=100.0
t=18000 100% T=36 P=39 B=45 (OBS t=18025) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=628 biofilter first <= 25% (controller critical= readout)
t=1131 power first <= 25% (controller critical= readout)
t=2426 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-845 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 153t in 4 spans
t=845-1906 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 119t in 3 spans
t=1906-2776 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 194t in 4 spans
t=2776-3793 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 96t in 2 spans
t=3793-4712 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 237t in 5 spans
t=4712-5740 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 152t in 3 spans
t=5740-6504 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 113t in 3 spans
t=6504-7433 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 238t in 4 spans
t=7433-8254 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 144t in 3 spans
t=8254-9081 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 88t in 2 spans
t=9081-9646 A0.C11 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 103t in 2 spans
t=9646-10391 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 91t in 3 spans
t=10391-11221 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 97t in 2 spans
t=11221-12273 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 74t in 2 spans
t=12273-12737 A0.C15 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 43t in 1 spans
t=12737-13560 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 140t in 4 spans
t=13560-14371 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 106t in 3 spans
t=14371-15373 A0.C18 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 122t in 3 spans
t=15373-16278 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 208t in 4 spans
t=16278-17067 A0.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 146t in 3 spans
t=17067-17862 A0.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 109t in 3 spans
t=17862-18000 A0.C22 Z0>Z2 120t | ABORTED no gather
t=0-18000 A0 SUMMARY cycles=22 gathers/trip={0: 1, 1: 1, 2: 1, 4: 19} zone_lanes={'T': 23, 'B/T': 20, 'P': 36} mean_cycle=817t idle=2773t (15.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 79, 'noop': 21, 'process': 79, 'deposit': 79}
t=47-873 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 173t in 4 spans
t=873-1954 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 158t in 4 spans
t=1954-2861 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 191t in 4 spans
t=2861-3890 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 165t in 4 spans
t=3890-4762 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 210t in 4 spans
t=4762-5825 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 174t in 4 spans
t=5825-6578 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 139t in 4 spans
t=6578-7450 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 206t in 4 spans
t=7450-8265 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 161t in 4 spans
t=8265-9114 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 152t in 4 spans
t=9114-9872 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 136t in 3 spans
t=9872-10765 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 174t in 5 spans
t=10765-11620 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 113t in 2 spans
t=11620-12630 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 133t in 4 spans
t=12630-13459 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 116t in 3 spans
t=13459-14297 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 144t in 4 spans
t=14297-15353 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 177t in 4 spans
t=15353-16245 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 174t in 4 spans
t=16245-17040 A1.C19 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 166t in 3 spans
t=17040-17836 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 116t in 3 spans
t=17836-18000 A1.C21 Z0>Z2 120t | gather x1 Z2(T)
t=0-18000 A1 SUMMARY cycles=21 gathers/trip={1: 1, 4: 20} zone_lanes={'T': 21, 'B/T': 20, 'P': 40} mean_cycle=855t idle=3205t (17.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 81, 'noop': 20, 'process': 80, 'deposit': 80}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17706-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17706 A1 process critical=power(36%) energy=100
t=17727 A0 deposit critical=power(36%) energy=100
t=17737 A0 process critical=thermal(36%) energy=100
t=17745 A1 deposit critical=thermal(36%) energy=100
t=17746 A1 process critical=thermal(36%) energy=100
t=17772 A0 deposit critical=thermal(36%) energy=100
t=17776 A0 process critical=thermal(36%) energy=100
t=17799 A1 deposit critical=thermal(36%) energy=100
t=17830 A0 deposit critical=thermal(36%) energy=100
t=17996 A1 gather critical=thermal(36%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=49 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 14, 'deposit': 13} bin_action_starts=38 | per-agent A0:25 A1:24
t=1800-3600 log_steps=45 {'process': 13, 'deposit': 12, 'gather': 16, 'noop': 4} bin_action_starts=37 | per-agent A0:23 A1:22
t=3600-5400 log_steps=46 {'deposit': 15, 'process': 13, 'gather': 16, 'noop': 2} bin_action_starts=37 | per-agent A0:22 A1:24
t=5400-7200 log_steps=59 {'noop': 6, 'process': 19, 'deposit': 18, 'gather': 16} bin_action_starts=43 | per-agent A0:30 A1:29
t=7200-9000 log_steps=59 {'deposit': 20, 'process': 19, 'gather': 16, 'noop': 4} bin_action_starts=43 | per-agent A0:29 A1:30
t=9000-10800 log_steps=54 {'process': 16, 'deposit': 16, 'gather': 18, 'noop': 4} bin_action_starts=45 | per-agent A0:26 A1:28
t=10800-12600 log_steps=48 {'noop': 4, 'process': 16, 'gather': 13, 'deposit': 15} bin_action_starts=36 | per-agent A0:23 A1:25
t=12600-14400 log_steps=56 {'deposit': 18, 'noop': 5, 'process': 17, 'gather': 16} bin_action_starts=43 | per-agent A0:29 A1:27
t=14400-16200 log_steps=50 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 14} bin_action_starts=38 | per-agent A0:25 A1:25
t=16200-18000 log_steps=55 {'deposit': 18, 'gather': 17, 'noop': 4, 'process': 16} bin_action_starts=43 | per-agent A0:27 A1:28
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 5000:1 6000:1 7000:1 8000:2 9000:1 11000:2 12000:1 14000:3 15000:1 16000:2 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 11/160

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=27 A1 move_to critical=thermal(20%) energy=100
t=173 A0 gather critical=thermal(19%) energy=100
t=198 A1 gather critical=thermal(19%) energy=100
t=213 A0 gather critical=thermal(19%) energy=99
t=217 A1 gather critical=thermal(19%) energy=99
t=237 A0 gather critical=thermal(19%) energy=98
t=256 A1 gather critical=thermal(19%) energy=98
t=291 A0 gather critical=thermal(19%) energy=97
t=309 A1 gather critical=thermal(19%) energy=97
t=529 A0 noop critical=thermal(18%) energy=92
t=551 A1 noop critical=thermal(18%) energy=91
t=569 A0 process critical=thermal(18%) energy=98
t=594 A1 process critical=thermal(18%) energy=97
t=610 A0 deposit critical=thermal(18%) energy=100
t=628 A0 process critical=biofilter(19%) energy=100
t=649 A1 deposit critical=biofilter(19%) energy=100
t=656 A1 process critical=biofilter(19%) energy=100
t=669 A0 deposit critical=biofilter(19%) energy=100
t=681 A0 process critical=biofilter(19%) energy=100
t=713 A1 deposit critical=biofilter(19%) energy=100
t=728 A0 deposit critical=biofilter(19%) energy=100
t=749 A1 process critical=biofilter(19%) energy=100
t=770 A0 process critical=biofilter(19%) energy=100
t=784 A1 deposit critical=biofilter(19%) energy=100
t=788 A1 process critical=biofilter(19%) energy=100
t=812 A0 deposit critical=biofilter(19%) energy=100
t=847 A1 deposit critical=biofilter(19%) energy=100
t=1106 A0 gather critical=biofilter(18%) energy=100
t=1123 A1 gather critical=biofilter(18%) energy=100
t=1131 A0 gather critical=power(18%) energy=99
t=1146 A1 gather critical=power(18%) energy=99
t=1160 A0 gather critical=power(18%) energy=99
t=1176 A1 gather critical=power(18%) energy=99
t=1204 A0 gather critical=power(18%) energy=98
t=1223 A1 gather critical=power(17%) energy=98
t=1610 A0 noop critical=power(15%) energy=91
t=1632 A1 noop critical=power(15%) energy=92
t=1643 A0 process critical=power(15%) energy=96
t=1657 A1 process critical=power(15%) energy=96
t=1680 A0 deposit critical=power(15%) energy=100
t=1691 A0 process critical=power(15%) energy=100
t=1713 A1 deposit critical=power(14%) energy=100
t=1718 A1 process critical=power(14%) energy=100
t=1731 A0 deposit critical=power(14%) energy=100
t=1740 A0 process critical=power(14%) energy=100
t=1750 A1 deposit critical=power(14%) energy=100
t=1772 A1 process critical=power(14%) energy=100
t=1789 A0 deposit critical=power(14%) energy=100
t=1810 A0 process critical=power(14%) energy=100
t=1836 A1 deposit critical=power(14%) energy=100
t=1861 A1 process critical=power(14%) energy=100
t=1866 A0 deposit critical=power(14%) energy=100
t=1903 A1 deposit critical=power(13%) energy=100
t=2082 A0 gather critical=power(12%) energy=100
t=2101 A0 gather critical=power(12%) energy=100
t=2122 A0 gather critical=power(12%) energy=99
t=2146 A1 gather critical=power(12%) energy=100
t=2165 A0 gather critical=power(12%) energy=99
t=2187 A1 gather critical=power(12%) energy=100
t=2208 A1 gather critical=power(11%) energy=99
t=2244 A1 gather critical=power(11%) energy=99
t=2426 A0 noop critical=power(10%) energy=90
t=2442 A0 process critical=power(10%) energy=92
t=2492 A0 deposit critical=power(10%) energy=99
t=2515 A1 noop critical=power(13%) energy=93
t=2542 A0 process critical=power(12%) energy=100
t=2554 A1 process critical=power(12%) energy=99
t=2581 A0 deposit critical=power(12%) energy=100
t=2618 A0 process critical=power(15%) energy=100
t=2637 A1 deposit critical=power(15%) energy=100
t=2644 A1 process critical=power(18%) energy=100
t=2662 A0 deposit critical=power(18%) energy=100
t=2689 A0 process critical=biofilter(19%) energy=100
t=2697 A1 deposit critical=biofilter(19%) energy=100
t=2719 A1 process critical=biofilter(19%) energy=100
t=2730 A0 deposit critical=biofilter(19%) energy=100
t=2778 A1 deposit critical=biofilter(19%) energy=100
t=2796 A1 process critical=biofilter(19%) energy=100
t=2828 A1 deposit critical=biofilter(19%) energy=100
t=3040 A0 gather critical=biofilter(19%) energy=100
t=3067 A0 gather critical=biofilter(19%) energy=99
t=3098 A0 gather critical=biofilter(19%) energy=99
t=3112 A1 gather critical=biofilter(19%) energy=100
t=3119 A0 gather critical=biofilter(19%) energy=98
t=3130 A1 gather critical=biofilter(19%) energy=99
t=3170 A1 gather critical=biofilter(19%) energy=99
t=3198 A1 gather critical=biofilter(18%) energy=98
t=3504 A0 noop critical=biofilter(18%) energy=91
t=3513 A0 process critical=biofilter(18%) energy=92
t=3551 A0 deposit critical=biofilter(18%) energy=97
t=3576 A1 noop critical=biofilter(20%) energy=90
t=3584 A0 process critical=biofilter(20%) energy=100
t=3585 A1 process critical=biofilter(20%) energy=92
t=3620 A0 deposit critical=biofilter(20%) energy=100
t=3649 A1 deposit critical=biofilter(22%) energy=100
t=3669 A0 process critical=biofilter(24%) energy=100
t=3687 A1 process critical=biofilter(24%) energy=100
t=3708 A0 deposit critical=biofilter(24%) energy=100
t=3721 A0 process critical=biofilter(26%) energy=100
t=3738 A1 deposit critical=biofilter(26%) energy=100
t=3743 A1 process critical=power(26%) energy=100
t=3763 A0 deposit critical=power(26%) energy=100
t=3785 A1 deposit critical=power(26%) energy=100
t=3807 A1 process critical=power(26%) energy=100
t=3838 A1 deposit critical=power(25%) energy=100
t=3993 A0 gather critical=power(24%) energy=100
t=4016 A0 gather critical=power(24%) energy=100
t=4036 A0 gather critical=power(24%) energy=99
t=4072 A1 gather critical=power(24%) energy=100
t=4090 A0 gather critical=power(24%) energy=99
t=4098 A1 gather critical=power(24%) energy=100
t=4123 A1 gather critical=power(24%) energy=99
t=4144 A1 gather critical=power(24%) energy=99
t=4335 A0 noop critical=power(22%) energy=90
t=4363 A0 process critical=power(22%) energy=94
t=4390 A1 noop critical=power(22%) energy=90
t=4412 A1 process critical=power(22%) energy=94
t=4429 A0 deposit critical=power(22%) energy=100
t=4453 A0 process critical=power(25%) energy=100
t=4468 A1 deposit critical=power(25%) energy=100
t=4488 A1 process critical=power(27%) energy=100
t=4507 A0 deposit critical=power(27%) energy=100
t=4524 A0 process critical=power(30%) energy=100
t=4553 A1 deposit critical=power(30%) energy=100
t=4583 A1 process critical=biofilter(32%) energy=100
t=4610 A0 deposit critical=biofilter(32%) energy=100
t=4611 A0 process critical=biofilter(32%) energy=100
t=4642 A1 deposit critical=biofilter(32%) energy=100
t=4664 A0 deposit critical=biofilter(32%) energy=100
t=4676 A1 process critical=biofilter(32%) energy=100
t=4717 A1 deposit critical=biofilter(32%) energy=100
t=4964 A0 gather critical=biofilter(31%) energy=100
t=4982 A0 gather critical=biofilter(31%) energy=99
t=5009 A0 gather critical=biofilter(31%) energy=99
t=5035 A1 gather critical=biofilter(31%) energy=100
t=5050 A0 gather critical=biofilter(31%) energy=98
t=5062 A1 gather critical=biofilter(31%) energy=99
t=5082 A1 gather critical=biofilter(31%) energy=99
t=5108 A1 gather critical=biofilter(31%) energy=98
t=5423 A0 noop critical=biofilter(31%) energy=91
t=5430 A0 process critical=biofilter(31%) energy=92
t=5475 A0 deposit critical=biofilter(31%) energy=98
t=5491 A1 noop critical=thermal(31%) energy=90
t=5510 A0 process critical=thermal(31%) energy=100
t=5523 A1 process critical=thermal(31%) energy=95
t=5564 A0 deposit critical=thermal(31%) energy=100
t=5585 A1 deposit critical=thermal(31%) energy=100
t=5597 A0 process critical=thermal(31%) energy=100
t=5627 A1 process critical=thermal(31%) energy=100
t=5628 A0 deposit critical=thermal(31%) energy=100
t=5645 A0 process critical=thermal(31%) energy=100
t=5666 A1 deposit critical=thermal(31%) energy=100
t=5690 A1 process critical=thermal(31%) energy=100
t=5707 A0 deposit critical=thermal(31%) energy=100
t=5741 A1 deposit critical=thermal(30%) energy=100
t=5755 A1 process critical=thermal(30%) energy=100
t=5795 A1 deposit critical=thermal(30%) energy=100
t=5886 A0 gather critical=thermal(30%) energy=100
t=5905 A0 gather critical=thermal(30%) energy=99
t=5936 A0 gather critical=thermal(30%) energy=98
t=5960 A0 gather critical=thermal(30%) energy=97
t=5992 A1 gather critical=thermal(30%) energy=100
t=6015 A1 gather critical=thermal(29%) energy=99
t=6038 A1 gather critical=thermal(29%) energy=98
t=6057 A1 gather critical=thermal(29%) energy=97
t=6212 A0 noop critical=thermal(29%) energy=91
t=6233 A0 process critical=thermal(29%) energy=94
t=6272 A0 deposit critical=thermal(28%) energy=99
t=6288 A1 noop critical=thermal(30%) energy=92
t=6306 A0 process critical=thermal(30%) energy=100
t=6317 A1 process critical=thermal(30%) energy=96
t=6339 A0 deposit critical=thermal(30%) energy=100
t=6354 A0 process critical=thermal(32%) energy=100
t=6367 A1 deposit critical=thermal(32%) energy=100
t=6386 A1 process critical=thermal(33%) energy=100
t=6406 A0 deposit critical=thermal(33%) energy=100
t=6426 A0 process critical=power(33%) energy=100
t=6446 A1 deposit critical=power(33%) energy=100
t=6455 A1 process critical=power(33%) energy=100
t=6462 A0 deposit critical=power(33%) energy=100
t=6500 A1 deposit critical=power(33%) energy=100
t=6517 A1 process critical=power(33%) energy=100
t=6549 A1 deposit critical=power(33%) energy=100
t=6701 A0 gather critical=power(32%) energy=100
t=6721 A0 gather critical=power(32%) energy=100
t=6748 A0 gather critical=power(32%) energy=99
t=6767 A1 gather critical=power(31%) energy=100
t=6784 A0 gather critical=power(31%) energy=99
t=6785 A1 gather critical=power(31%) energy=100
t=6823 A1 gather critical=power(31%) energy=99
t=6850 A1 gather critical=power(31%) energy=99
t=7034 A0 noop critical=power(30%) energy=91
t=7055 A0 process critical=power(30%) energy=94
t=7099 A1 noop critical=power(29%) energy=91
t=7115 A0 deposit critical=power(29%) energy=100
t=7128 A1 process critical=power(32%) energy=95
t=7139 A0 process critical=power(32%) energy=100
t=7177 A1 deposit critical=power(32%) energy=100
t=7200 A0 deposit critical=power(33%) energy=100
t=7227 A1 process critical=thermal(35%) energy=100
t=7265 A0 process critical=thermal(35%) energy=100
t=7287 A1 deposit critical=thermal(35%) energy=100
t=7307 A1 process critical=thermal(35%) energy=100
t=7312 A0 deposit critical=thermal(35%) energy=100
t=7326 A0 process critical=thermal(35%) energy=100
t=7360 A1 deposit critical=thermal(34%) energy=100
t=7380 A0 deposit critical=thermal(34%) energy=100
t=7395 A1 process critical=thermal(34%) energy=100
t=7429 A1 deposit critical=thermal(34%) energy=100
t=7588 A0 gather critical=thermal(34%) energy=100
t=7616 A1 gather critical=thermal(33%) energy=100
t=7636 A0 gather critical=thermal(33%) energy=99
t=7651 A1 gather critical=thermal(33%) energy=99
t=7660 A0 gather critical=thermal(33%) energy=98
t=7671 A1 gather critical=thermal(33%) energy=98
t=7692 A0 gather critical=thermal(33%) energy=97
t=7713 A1 gather critical=thermal(33%) energy=97
t=7926 A0 noop critical=thermal(32%) energy=91
t=7953 A1 noop critical=thermal(32%) energy=90
t=7969 A0 process critical=thermal(32%) energy=97
t=7997 A1 process critical=thermal(32%) energy=97
t=8017 A0 deposit critical=thermal(32%) energy=100
t=8019 A0 process critical=thermal(33%) energy=100
t=8045 A1 deposit critical=thermal(33%) energy=100
t=8059 A1 process critical=thermal(34%) energy=100
t=8060 A0 deposit critical=thermal(34%) energy=100
t=8077 A0 process critical=thermal(35%) energy=100
t=8094 A1 deposit critical=thermal(35%) energy=100
t=8100 A1 process critical=thermal(36%) energy=100
t=8111 A0 deposit critical=thermal(36%) energy=100
t=8131 A0 process critical=thermal(37%) energy=100
t=8158 A1 deposit critical=thermal(36%) energy=100
t=8183 A1 process critical=power(37%) energy=100
t=8209 A0 deposit critical=power(37%) energy=100
t=8235 A1 deposit critical=power(36%) energy=100
t=8427 A0 gather critical=power(35%) energy=100
t=8451 A1 gather critical=power(35%) energy=100
t=8470 A0 gather critical=power(35%) energy=100
t=8474 A1 gather critical=power(35%) energy=100
t=8495 A0 gather critical=power(35%) energy=99
t=8507 A1 gather critical=power(35%) energy=99
t=8527 A0 gather critical=power(35%) energy=99
t=8549 A1 gather critical=power(34%) energy=99
t=8805 A0 noop critical=power(33%) energy=92
t=8808 A1 noop critical=power(33%) energy=92
t=8833 A0 process critical=power(33%) energy=96
t=8838 A1 process critical=power(33%) energy=97
t=8874 A0 deposit critical=power(32%) energy=100
t=8882 A1 deposit critical=power(35%) energy=100
t=8885 A0 process critical=power(36%) energy=100
t=8902 A1 process critical=power(36%) energy=100
t=8918 A0 deposit critical=power(36%) energy=100
t=8928 A0 process critical=thermal(37%) energy=100
t=8938 A1 deposit critical=thermal(36%) energy=100
t=8946 A1 process critical=thermal(36%) energy=100
t=8983 A0 deposit critical=thermal(36%) energy=100
t=8994 A1 deposit critical=thermal(36%) energy=100
t=9018 A0 process critical=thermal(36%) energy=100
t=9023 A1 process critical=thermal(36%) energy=100
t=9049 A0 deposit critical=thermal(36%) energy=100
t=9082 A1 deposit critical=thermal(36%) energy=100
t=9229 A0 gather critical=thermal(35%) energy=100
t=9259 A0 gather critical=thermal(35%) energy=99
t=9260 A1 gather critical=thermal(35%) energy=100
t=9288 A1 gather critical=thermal(35%) energy=99
t=9308 A1 gather critical=thermal(35%) energy=98
t=9331 A1 gather critical=thermal(35%) energy=97
t=9460 A0 noop critical=thermal(35%) energy=90
t=9463 A0 process critical=thermal(35%) energy=91
t=9500 A0 deposit critical=thermal(34%) energy=96
t=9526 A0 process critical=thermal(35%) energy=100
t=9556 A1 noop critical=thermal(35%) energy=92
t=9583 A0 deposit critical=thermal(35%) energy=100
t=9600 A1 process critical=thermal(36%) energy=98
t=9649 A1 deposit critical=thermal(36%) energy=100
t=9677 A1 process critical=thermal(37%) energy=100
t=9709 A1 deposit critical=thermal(37%) energy=100
t=9729 A1 process critical=power(37%) energy=100
t=9765 A1 deposit critical=power(37%) energy=100
t=9777 A1 process critical=power(37%) energy=100
t=9811 A0 gather critical=power(37%) energy=100
t=9830 A1 deposit critical=power(37%) energy=100
t=9841 A0 gather critical=power(36%) energy=99
t=9878 A0 gather critical=power(36%) energy=98
t=9895 A0 gather critical=power(36%) energy=97
t=10043 A1 gather critical=power(35%) energy=100
t=10082 A1 gather critical=power(35%) energy=100
t=10108 A1 gather critical=power(35%) energy=99
t=10115 A0 noop critical=power(35%) energy=90
t=10141 A0 process critical=power(35%) energy=94
t=10158 A1 gather critical=power(35%) energy=99
t=10187 A0 deposit critical=power(34%) energy=100
t=10211 A0 process critical=power(34%) energy=100
t=10254 A0 deposit critical=power(34%) energy=100
t=10266 A0 process critical=power(34%) energy=100
t=10299 A0 deposit critical=power(34%) energy=100
t=10317 A0 process critical=power(34%) energy=100
t=10359 A0 deposit critical=power(33%) energy=100
t=10451 A1 noop critical=power(33%) energy=94
t=10476 A1 process critical=power(33%) energy=97
t=10523 A1 deposit critical=power(32%) energy=100
t=10544 A1 process critical=power(35%) energy=100
t=10568 A0 gather critical=power(35%) energy=100
t=10587 A1 deposit critical=power(35%) energy=100
t=10608 A0 gather critical=power(36%) energy=100
t=10628 A1 process critical=power(36%) energy=100
t=10636 A0 gather critical=power(36%) energy=99
t=10660 A1 deposit critical=power(35%) energy=100
t=10674 A0 gather critical=power(36%) energy=99
t=10683 A1 process critical=power(36%) energy=100
t=10724 A1 deposit critical=power(36%) energy=100
t=10926 A0 noop critical=power(36%) energy=92
t=10949 A0 process critical=power(36%) energy=95
t=10968 A1 gather critical=power(36%) energy=100
t=10990 A0 deposit critical=power(35%) energy=100
t=11013 A1 gather critical=power(36%) energy=100
t=11038 A0 process critical=power(36%) energy=100
t=11039 A1 gather critical=power(36%) energy=99
t=11058 A1 gather critical=power(36%) energy=99
t=11075 A0 deposit critical=power(36%) energy=100
t=11106 A0 process critical=power(37%) energy=100
t=11141 A0 deposit critical=power(36%) energy=100
t=11159 A0 process critical=biofilter(37%) energy=100
t=11199 A0 deposit critical=biofilter(37%) energy=100
t=11326 A1 noop critical=biofilter(36%) energy=91
t=11334 A1 process critical=biofilter(36%) energy=93
t=11373 A1 deposit critical=biofilter(36%) energy=98
t=11384 A1 process critical=biofilter(36%) energy=99
t=11428 A1 deposit critical=biofilter(36%) energy=100
t=11460 A1 process critical=biofilter(36%) energy=100
t=11487 A0 gather critical=biofilter(36%) energy=100
t=11500 A1 deposit critical=biofilter(36%) energy=100
t=11503 A1 process critical=biofilter(36%) energy=100
t=11517 A0 gather critical=biofilter(36%) energy=99
t=11536 A1 deposit critical=biofilter(36%) energy=100
t=11574 A0 gather critical=biofilter(36%) energy=99
t=11631 A0 gather critical=biofilter(36%) energy=98
t=11878 A1 gather critical=thermal(35%) energy=100
t=11906 A1 gather critical=thermal(35%) energy=99
t=11938 A1 gather critical=thermal(35%) energy=99
t=11975 A1 gather critical=thermal(35%) energy=98
t=12008 A0 noop critical=thermal(35%) energy=91
t=12017 A0 process critical=thermal(35%) energy=92
t=12069 A0 deposit critical=thermal(35%) energy=99
t=12091 A0 process critical=thermal(35%) energy=100
t=12129 A0 deposit critical=thermal(35%) energy=100
t=12145 A0 process critical=thermal(34%) energy=100
t=12183 A0 deposit critical=thermal(34%) energy=100
t=12205 A0 process critical=thermal(34%) energy=100
t=12239 A0 deposit critical=thermal(34%) energy=100
t=12345 A1 noop critical=thermal(34%) energy=90
t=12357 A1 process critical=thermal(34%) energy=92
t=12406 A1 deposit critical=thermal(33%) energy=99
t=12428 A1 process critical=power(35%) energy=100
t=12440 A0 gather critical=power(35%) energy=100
t=12466 A1 deposit critical=power(34%) energy=100
t=12491 A1 process critical=power(34%) energy=100
t=12541 A1 deposit critical=power(34%) energy=100
t=12553 A1 process critical=power(34%) energy=100
t=12600 A1 deposit critical=power(34%) energy=100
t=12638 A0 noop critical=power(33%) energy=91
t=12644 A0 process critical=power(33%) energy=92
t=12687 A0 deposit critical=power(33%) energy=98
t=12813 A1 gather critical=power(32%) energy=100
t=12832 A1 gather critical=power(32%) energy=100
t=12867 A1 gather critical=power(32%) energy=99
t=12897 A1 gather critical=power(32%) energy=99
t=12927 A0 gather critical=power(32%) energy=100
t=12958 A0 gather critical=power(31%) energy=100
t=12981 A0 gather critical=power(31%) energy=99
t=13006 A0 gather critical=power(31%) energy=99
t=13162 A1 noop critical=power(30%) energy=90
t=13182 A1 process critical=power(30%) energy=93
t=13220 A1 deposit critical=power(30%) energy=98
t=13233 A1 process critical=power(33%) energy=100
t=13261 A0 noop critical=power(32%) energy=92
t=13280 A0 process critical=power(32%) energy=94
t=13297 A1 deposit critical=power(32%) energy=100
t=13307 A1 process critical=power(33%) energy=100
t=13321 A0 deposit critical=power(33%) energy=100
t=13342 A0 process critical=power(34%) energy=100
t=13362 A1 deposit critical=power(34%) energy=100
t=13371 A1 process critical=power(35%) energy=100
t=13380 A0 deposit critical=power(35%) energy=100
t=13399 A0 process critical=power(36%) energy=100
t=13416 A1 deposit critical=power(35%) energy=100
t=13446 A0 deposit critical=power(36%) energy=100
t=13469 A0 process critical=power(37%) energy=100
t=13523 A0 deposit critical=power(37%) energy=100
t=13646 A1 gather critical=power(37%) energy=100
t=13668 A1 gather critical=power(37%) energy=100
t=13704 A1 gather critical=power(37%) energy=99
t=13729 A1 gather critical=power(37%) energy=99
t=13752 A0 gather critical=power(36%) energy=100
t=13788 A0 gather critical=power(36%) energy=100
t=13817 A0 gather critical=power(36%) energy=99
t=13834 A0 gather critical=power(36%) energy=99
t=13997 A1 noop critical=power(35%) energy=91
t=14013 A1 process critical=power(35%) energy=93
t=14049 A1 deposit critical=power(35%) energy=98
t=14070 A1 process critical=power(36%) energy=100
t=14096 A0 noop critical=power(36%) energy=91
t=14103 A0 process critical=power(36%) energy=92
t=14129 A1 deposit critical=power(36%) energy=100
t=14143 A1 process critical=power(37%) energy=100
t=14150 A0 deposit critical=power(37%) energy=98
t=14162 A0 process critical=power(38%) energy=100
t=14182 A1 deposit critical=power(38%) energy=100
t=14206 A1 process critical=power(39%) energy=100
t=14207 A0 deposit critical=power(39%) energy=100
t=14214 A0 process critical=biofilter(39%) energy=100
t=14250 A1 deposit critical=power(39%) energy=100
t=14272 A0 deposit critical=biofilter(39%) energy=100
t=14293 A0 process critical=biofilter(39%) energy=100
t=14325 A0 deposit critical=biofilter(39%) energy=100
t=14548 A1 gather critical=biofilter(39%) energy=100
t=14567 A1 gather critical=biofilter(39%) energy=99
t=14600 A1 gather critical=biofilter(39%) energy=99
t=14626 A0 gather critical=biofilter(39%) energy=100
t=14638 A1 gather critical=biofilter(39%) energy=98
t=14655 A0 gather critical=biofilter(39%) energy=99
t=14689 A0 gather critical=biofilter(39%) energy=99
t=14710 A0 gather critical=biofilter(39%) energy=98
t=15021 A1 noop critical=power(38%) energy=91
t=15036 A1 process critical=power(38%) energy=93
t=15075 A0 noop critical=power(37%) energy=90
t=15076 A1 deposit critical=power(37%) energy=99
t=15094 A0 process critical=power(37%) energy=93
t=15100 A1 process critical=power(37%) energy=100
t=15142 A0 deposit critical=power(37%) energy=99
t=15155 A1 deposit critical=power(37%) energy=100
t=15156 A0 process critical=power(37%) energy=100
t=15157 A1 process critical=power(37%) energy=100
t=15214 A0 deposit critical=power(36%) energy=100
t=15234 A1 deposit critical=power(36%) energy=100
t=15249 A0 process critical=power(36%) energy=100
t=15257 A1 process critical=power(36%) energy=100
t=15284 A0 deposit critical=power(36%) energy=100
t=15296 A0 process critical=power(36%) energy=100
t=15311 A1 deposit critical=power(36%) energy=100
t=15335 A0 deposit critical=power(36%) energy=100
t=15530 A1 gather critical=power(35%) energy=100
t=15546 A0 gather critical=power(34%) energy=100
t=15573 A1 gather critical=power(34%) energy=100
t=15592 A0 gather critical=power(34%) energy=100
t=15617 A1 gather critical=power(34%) energy=99
t=15619 A0 gather critical=power(34%) energy=99
t=15643 A1 gather critical=power(34%) energy=99
t=15666 A0 gather critical=power(34%) energy=99
t=15907 A1 noop critical=power(32%) energy=90
t=15910 A0 noop critical=power(32%) energy=90
t=15931 A1 process critical=power(32%) energy=94
t=15950 A0 process critical=power(32%) energy=96
t=15975 A1 deposit critical=power(32%) energy=100
t=16003 A1 process critical=thermal(34%) energy=100
t=16015 A0 deposit critical=thermal(34%) energy=100
t=16033 A0 process critical=thermal(34%) energy=100
t=16052 A1 deposit critical=thermal(34%) energy=100
t=16078 A1 process critical=thermal(34%) energy=100
t=16079 A0 deposit critical=thermal(34%) energy=100
t=16083 A0 process critical=thermal(34%) energy=100
t=16123 A1 deposit critical=thermal(34%) energy=100
t=16146 A0 deposit critical=thermal(33%) energy=100
t=16160 A1 process critical=thermal(33%) energy=100
t=16188 A0 process critical=thermal(33%) energy=100
t=16203 A1 deposit critical=thermal(33%) energy=100
t=16235 A0 deposit critical=thermal(33%) energy=100
t=16390 A1 gather critical=thermal(33%) energy=100
t=16409 A1 gather critical=thermal(32%) energy=99
t=16421 A0 gather critical=thermal(32%) energy=100
t=16426 A1 gather critical=thermal(32%) energy=98
t=16448 A0 gather critical=thermal(32%) energy=99
t=16449 A1 gather critical=thermal(32%) energy=97
t=16486 A0 gather critical=thermal(32%) energy=98
t=16520 A0 gather critical=thermal(32%) energy=97
t=16695 A1 noop critical=thermal(31%) energy=90
t=16717 A1 process critical=thermal(31%) energy=93
t=16745 A0 noop critical=thermal(31%) energy=92
t=16761 A0 process critical=thermal(31%) energy=94
t=16773 A1 deposit critical=thermal(31%) energy=100
t=16799 A1 process critical=thermal(33%) energy=100
t=16820 A0 deposit critical=thermal(33%) energy=100
t=16839 A0 process critical=thermal(34%) energy=100
t=16845 A1 deposit critical=thermal(34%) energy=100
t=16846 A1 process critical=thermal(35%) energy=100
t=16881 A0 deposit critical=thermal(35%) energy=100
t=16895 A1 deposit critical=thermal(36%) energy=100
t=16911 A0 process critical=power(36%) energy=100
t=16925 A1 process critical=power(36%) energy=100
t=16945 A0 deposit critical=power(36%) energy=100
t=16961 A0 process critical=power(36%) energy=100
t=16991 A1 deposit critical=power(36%) energy=100
t=17006 A0 deposit critical=power(35%) energy=100
t=17211 A1 gather critical=power(34%) energy=100
t=17234 A1 gather critical=power(34%) energy=100
t=17247 A0 gather critical=power(34%) energy=100
t=17257 A1 gather critical=power(34%) energy=99
t=17266 A0 gather critical=power(34%) energy=100
t=17281 A1 gather critical=power(34%) energy=99
t=17304 A0 gather critical=power(34%) energy=99
t=17338 A0 gather critical=power(33%) energy=99
t=17552 A1 noop critical=power(32%) energy=91
t=17570 A1 process critical=power(32%) energy=94
t=17594 A0 noop critical=power(32%) energy=91
t=17604 A0 process critical=power(32%) energy=92
t=17618 A1 deposit critical=power(32%) energy=100
t=17633 A1 process critical=power(35%) energy=100
t=17659 A0 deposit critical=power(34%) energy=100
t=17667 A0 process critical=power(35%) energy=100
t=17684 A1 deposit critical=power(35%) energy=100
t=17706 A1 process critical=power(36%) energy=100
t=17727 A0 deposit critical=power(36%) energy=100
t=17737 A0 process critical=thermal(36%) energy=100
t=17745 A1 deposit critical=thermal(36%) energy=100
t=17746 A1 process critical=thermal(36%) energy=100
t=17772 A0 deposit critical=thermal(36%) energy=100
t=17776 A0 process critical=thermal(36%) energy=100
t=17799 A1 deposit critical=thermal(36%) energy=100
t=17830 A0 deposit critical=thermal(36%) energy=100
t=17996 A1 gather critical=thermal(36%) energy=100
