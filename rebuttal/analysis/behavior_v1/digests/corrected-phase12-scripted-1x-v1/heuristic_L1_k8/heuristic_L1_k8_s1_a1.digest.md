## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k8/s1_a1 controller=heuristic condition=heuristic_L1_k8 config=level1_1x arm=k8 K=8 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=25.66 cv=1.73 dispatches=702 log_steps=603 deposits(bin)=182
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9774 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=50 P=9 B=17 (OBS t=2006) I=100.0
t=3600 20% T=45 P=21 B=30 (OBS t=3503) I=100.0
t=5400 30% T=37 P=40 B=43 (OBS t=5501) I=100.0
t=7200 40% T=41 P=39 B=40 (OBS t=7001) I=100.0
t=9000 50% T=49 P=37 B=36 (OBS t=9010) I=100.0
t=10800 60% T=42 P=35 B=46 (OBS t=11003) I=100.0
t=12600 70% T=36 P=40 B=43 (OBS t=12509) I=100.0
t=14400 80% T=38 P=36 B=40 (OBS t=14500) I=100.0
t=16200 90% T=39 P=35 B=37 (OBS t=16000) I=100.0
t=18000 100% T=32 P=34 B=47 (OBS t=18001) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=504 biofilter first <= 25% (controller critical= readout)
t=899 power first <= 25% (controller critical= readout)
t=1819 power first <= 10% (controller critical= readout)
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
t=6159-6874 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6874-7792 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 25t in 1 spans
t=7792-8501 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 25t in 1 spans
t=8501-9208 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 37t in 1 spans
t=9208-10107 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=10107-10827 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 27t in 1 spans
t=10827-11533 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=11533-12245 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12245-12868 A0.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=12868-13419 A0.C18 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 25t in 1 spans
t=13419-14160 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 60t in 2 spans
t=14160-14916 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 36t in 1 spans
t=14916-15407 A0.C21 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=15407-16150 A0.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 33t in 1 spans
t=16150-17063 A0.C23 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 26t in 1 spans
t=17063-17607 A0.C24 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=17607-18000 A0.C25 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 ?t
t=0-18000 A0 SUMMARY cycles=25 gathers/trip={2: 3, 4: 22} zone_lanes={'T': 18, 'B/T': 24, 'P': 52} mean_cycle=719t idle=410t (2.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 94, 'noop': 24, 'process': 90, 'deposit': 90}
t=34-669 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=669-1601 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1601-2370 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 104t in 3 spans
t=2370-3267 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=3267-3967 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 30t in 1 spans
t=3967-4859 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4859-5543 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=5543-6091 A1.C8 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=6091-6817 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6817-7491 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7491-8143 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=8143-8841 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8841-9764 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=9764-10465 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10465-11192 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 31t in 1 spans
t=11192-11670 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11670-12357 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12357-13013 A1.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=13013-13638 A1.C19 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 29t in 1 spans
t=13638-14152 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 27t in 1 spans
t=14152-14871 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 29t in 1 spans
t=14871-15506 A1.C22 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=15506-16230 A1.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 61t in 2 spans
t=16230-17132 A1.C24 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 27t in 1 spans
t=17132-17829 A1.C25 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 30t in 1 spans
t=17829-18000 A1.C26 Z0>Z2 120t | gather x2 Z2(T)x2
t=0-18000 A1 SUMMARY cycles=26 gathers/trip={1: 2, 2: 1, 3: 2, 4: 21} zone_lanes={'T': 21, 'B/T': 20, 'P': 53} mean_cycle=691t idle=368t (2.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 94, 'noop': 25, 'process': 92, 'deposit': 92}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17713-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17713 A1 process critical=thermal(33%) energy=100
t=17747 A1 deposit critical=thermal(32%) energy=100
t=17749 A1 process critical=thermal(32%) energy=100
t=17759 A0 gather critical=thermal(32%) energy=100
t=17787 A0 gather critical=thermal(32%) energy=99
t=17795 A1 deposit critical=thermal(32%) energy=100
t=17815 A0 gather critical=thermal(32%) energy=98
t=17834 A0 gather critical=thermal(32%) energy=97
t=17974 A1 gather critical=thermal(32%) energy=100
t=17992 A1 gather critical=thermal(32%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=58 {'move_to': 2, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=46 | per-agent A0:29 A1:29
t=1800-3600 log_steps=56 {'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=46 | per-agent A0:28 A1:28
t=3600-5400 log_steps=60 {'noop': 6, 'process': 20, 'deposit': 18, 'gather': 16} bin_action_starts=44 | per-agent A0:30 A1:30
t=5400-7200 log_steps=67 {'deposit': 21, 'process': 19, 'gather': 23, 'noop': 4} bin_action_starts=53 | per-agent A0:35 A1:32
t=7200-9000 log_steps=63 {'noop': 6, 'process': 21, 'deposit': 20, 'gather': 16} bin_action_starts=47 | per-agent A0:28 A1:35
t=9000-10800 log_steps=63 {'deposit': 20, 'process': 19, 'gather': 20, 'noop': 4} bin_action_starts=48 | per-agent A0:33 A1:30
t=10800-12600 log_steps=60 {'noop': 5, 'process': 17, 'gather': 21, 'deposit': 17} bin_action_starts=50 | per-agent A0:30 A1:30
t=12600-14400 log_steps=59 {'noop': 6, 'process': 18, 'deposit': 18, 'gather': 17} bin_action_starts=45 | per-agent A0:32 A1:27
t=14400-16200 log_steps=65 {'gather': 15, 'noop': 6, 'process': 22, 'deposit': 22} bin_action_starts=48 | per-agent A0:30 A1:35
t=16200-18000 log_steps=52 {'gather': 20, 'noop': 4, 'process': 14, 'deposit': 14} bin_action_starts=44 | per-agent A0:24 A1:28
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:2 4000:1 5000:2 7000:3 8000:1 9000:1 12000:2 14000:1 15000:1 16000:4 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 17/188

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=14 A1 move_to critical=thermal(20%) energy=100
t=162 A0 gather critical=thermal(19%) energy=100
t=175 A1 gather critical=thermal(19%) energy=100
t=184 A0 gather critical=thermal(19%) energy=99
t=196 A1 gather critical=thermal(19%) energy=99
t=203 A0 gather critical=thermal(19%) energy=98
t=212 A1 gather critical=thermal(19%) energy=98
t=224 A0 gather critical=thermal(19%) energy=97
t=235 A1 gather critical=thermal(19%) energy=97
t=447 A0 noop critical=thermal(18%) energy=91
t=461 A1 noop critical=thermal(18%) energy=91
t=464 A0 process critical=thermal(18%) energy=94
t=467 A1 process critical=thermal(18%) energy=92
t=495 A0 deposit critical=thermal(18%) energy=98
t=504 A0 process critical=biofilter(19%) energy=99
t=508 A1 deposit critical=biofilter(19%) energy=98
t=518 A1 process critical=biofilter(19%) energy=99
t=536 A0 deposit critical=biofilter(19%) energy=100
t=538 A0 process critical=biofilter(19%) energy=100
t=554 A1 deposit critical=biofilter(19%) energy=100
t=555 A1 process critical=biofilter(19%) energy=100
t=574 A0 deposit critical=biofilter(19%) energy=100
t=581 A0 process critical=biofilter(19%) energy=100
t=589 A1 deposit critical=biofilter(19%) energy=100
t=603 A1 process critical=biofilter(19%) energy=100
t=613 A0 deposit critical=biofilter(19%) energy=100
t=639 A1 deposit critical=biofilter(19%) energy=100
t=899 A0 gather critical=power(18%) energy=100
t=922 A1 gather critical=power(18%) energy=100
t=935 A0 gather critical=power(18%) energy=99
t=938 A1 gather critical=power(18%) energy=99
t=957 A0 gather critical=power(17%) energy=99
t=973 A1 gather critical=power(17%) energy=99
t=980 A0 gather critical=power(17%) energy=98
t=996 A1 gather critical=power(17%) energy=98
t=1366 A0 noop critical=power(14%) energy=92
t=1372 A1 noop critical=power(14%) energy=91
t=1385 A0 process critical=power(14%) energy=94
t=1396 A1 process critical=power(14%) energy=95
t=1421 A0 deposit critical=power(14%) energy=99
t=1427 A0 process critical=power(14%) energy=100
t=1432 A1 deposit critical=power(14%) energy=100
t=1447 A1 process critical=power(13%) energy=100
t=1468 A0 deposit critical=power(13%) energy=100
t=1476 A0 process critical=power(13%) energy=100
t=1480 A1 deposit critical=power(13%) energy=100
t=1488 A1 process critical=power(13%) energy=100
t=1513 A0 deposit critical=power(13%) energy=100
t=1525 A0 process critical=power(13%) energy=100
t=1526 A1 deposit critical=power(13%) energy=100
t=1532 A1 process critical=power(13%) energy=100
t=1562 A0 deposit critical=power(13%) energy=100
t=1565 A1 deposit critical=power(12%) energy=100
t=1765 A0 gather critical=power(11%) energy=100
t=1777 A1 gather critical=power(11%) energy=100
t=1783 A0 gather critical=power(11%) energy=100
t=1796 A1 gather critical=power(11%) energy=100
t=1800 A0 gather critical=power(11%) energy=99
t=1819 A1 gather critical=power(10%) energy=99
t=1833 A0 gather critical=power(10%) energy=99
t=1843 A1 gather critical=power(10%) energy=99
t=2083 A0 noop critical=power(8%) energy=91
t=2093 A1 noop critical=power(8%) energy=91
t=2105 A0 process critical=power(8%) energy=94
t=2110 A1 process critical=power(8%) energy=93
t=2150 A0 deposit critical=power(8%) energy=100
t=2158 A1 deposit critical=power(11%) energy=100
t=2165 A0 process critical=power(14%) energy=100
t=2172 A1 process critical=power(14%) energy=100
t=2206 A0 deposit critical=power(13%) energy=100
t=2217 A1 deposit critical=biofilter(16%) energy=100
t=2226 A0 process critical=biofilter(16%) energy=100
t=2238 A1 process critical=biofilter(16%) energy=100
t=2266 A0 deposit critical=biofilter(16%) energy=100
t=2274 A0 process critical=biofilter(16%) energy=100
t=2289 A1 deposit critical=biofilter(16%) energy=100
t=2304 A1 process critical=biofilter(16%) energy=100
t=2317 A0 deposit critical=biofilter(16%) energy=100
t=2344 A1 deposit critical=biofilter(16%) energy=100
t=2596 A0 gather critical=biofilter(16%) energy=100
t=2618 A0 gather critical=biofilter(15%) energy=99
t=2626 A1 gather critical=biofilter(15%) energy=100
t=2634 A0 gather critical=biofilter(15%) energy=99
t=2646 A1 gather critical=biofilter(15%) energy=99
t=2653 A0 gather critical=biofilter(15%) energy=98
t=2671 A1 gather critical=biofilter(15%) energy=99
t=2691 A1 gather critical=biofilter(15%) energy=98
t=3023 A0 noop critical=biofilter(15%) energy=90
t=3035 A0 process critical=biofilter(15%) energy=92
t=3056 A1 noop critical=biofilter(15%) energy=90
t=3065 A1 process critical=biofilter(15%) energy=92
t=3072 A0 deposit critical=biofilter(15%) energy=97
t=3074 A0 process critical=biofilter(17%) energy=97
t=3106 A1 deposit critical=biofilter(17%) energy=97
t=3112 A0 deposit critical=biofilter(19%) energy=100
t=3115 A1 process critical=biofilter(21%) energy=98
t=3121 A0 process critical=biofilter(21%) energy=100
t=3151 A1 deposit critical=biofilter(21%) energy=100
t=3159 A0 deposit critical=biofilter(23%) energy=100
t=3168 A1 process critical=power(24%) energy=100
t=3173 A0 process critical=power(24%) energy=100
t=3199 A1 deposit critical=power(23%) energy=100
t=3209 A1 process critical=power(23%) energy=100
t=3219 A0 deposit critical=power(23%) energy=100
t=3243 A1 deposit critical=power(23%) energy=100
t=3426 A0 gather critical=power(22%) energy=100
t=3440 A1 gather critical=power(21%) energy=100
t=3451 A0 gather critical=power(21%) energy=100
t=3457 A1 gather critical=power(21%) energy=100
t=3467 A0 gather critical=power(21%) energy=99
t=3479 A1 gather critical=power(21%) energy=99
t=3487 A0 gather critical=power(21%) energy=99
t=3503 A1 gather critical=power(21%) energy=99
t=3729 A0 noop critical=power(19%) energy=90
t=3732 A0 process critical=power(19%) energy=91
t=3756 A1 noop critical=power(19%) energy=91
t=3763 A1 process critical=power(19%) energy=92
t=3772 A0 deposit critical=power(19%) energy=96
t=3776 A0 process critical=power(22%) energy=96
t=3797 A1 deposit critical=power(22%) energy=97
t=3811 A1 process critical=power(25%) energy=99
t=3825 A0 deposit critical=power(24%) energy=100
t=3835 A0 process critical=power(27%) energy=100
t=3842 A1 deposit critical=power(27%) energy=100
t=3847 A1 process critical=biofilter(29%) energy=100
t=3873 A0 deposit critical=biofilter(29%) energy=100
t=3881 A0 process critical=biofilter(29%) energy=100
t=3896 A1 deposit critical=biofilter(29%) energy=100
t=3907 A1 process critical=biofilter(29%) energy=100
t=3915 A0 deposit critical=biofilter(29%) energy=100
t=3938 A1 deposit critical=biofilter(29%) energy=100
t=4197 A0 gather critical=biofilter(29%) energy=100
t=4213 A0 gather critical=biofilter(29%) energy=99
t=4217 A1 gather critical=biofilter(29%) energy=100
t=4234 A0 gather critical=biofilter(29%) energy=99
t=4246 A1 gather critical=biofilter(29%) energy=99
t=4255 A0 gather critical=biofilter(29%) energy=98
t=4267 A1 gather critical=biofilter(29%) energy=99
t=4283 A1 gather critical=biofilter(29%) energy=98
t=4629 A0 noop critical=biofilter(28%) energy=91
t=4637 A0 process critical=biofilter(28%) energy=93
t=4653 A1 noop critical=biofilter(28%) energy=91
t=4660 A1 process critical=biofilter(28%) energy=92
t=4670 A0 deposit critical=biofilter(28%) energy=97
t=4673 A0 process critical=biofilter(30%) energy=97
t=4693 A1 deposit critical=biofilter(30%) energy=96
t=4703 A1 process critical=biofilter(32%) energy=97
t=4709 A0 deposit critical=biofilter(32%) energy=100
t=4724 A0 process critical=biofilter(34%) energy=100
t=4735 A1 deposit critical=biofilter(34%) energy=100
t=4739 A1 process critical=power(35%) energy=100
t=4755 A0 deposit critical=power(35%) energy=100
t=4766 A0 process critical=power(35%) energy=100
t=4779 A1 deposit critical=power(35%) energy=100
t=4785 A1 process critical=power(35%) energy=100
t=4806 A0 deposit critical=power(35%) energy=100
t=4828 A1 deposit critical=power(34%) energy=100
t=5012 A0 gather critical=power(33%) energy=100
t=5029 A0 gather critical=power(33%) energy=100
t=5035 A1 gather critical=power(33%) energy=100
t=5055 A0 gather critical=power(33%) energy=99
t=5068 A1 gather critical=power(32%) energy=100
t=5072 A0 gather critical=power(32%) energy=99
t=5085 A1 gather critical=power(32%) energy=99
t=5107 A1 gather critical=power(32%) energy=99
t=5326 A0 noop critical=power(30%) energy=91
t=5330 A0 process critical=power(30%) energy=92
t=5355 A1 noop critical=power(30%) energy=90
t=5356 A1 process critical=power(30%) energy=90
t=5368 A0 deposit critical=power(30%) energy=97
t=5376 A0 process critical=power(33%) energy=98
t=5387 A1 deposit critical=power(33%) energy=94
t=5393 A1 process critical=power(34%) energy=95
t=5410 A0 deposit critical=power(34%) energy=100
t=5411 A0 process critical=power(37%) energy=100
t=5424 A1 deposit critical=power(37%) energy=99
t=5432 A1 process critical=power(38%) energy=100
t=5447 A0 deposit critical=power(37%) energy=100
t=5455 A0 process critical=thermal(38%) energy=100
t=5467 A1 deposit critical=thermal(37%) energy=100
t=5480 A1 process critical=thermal(37%) energy=100
t=5492 A0 deposit critical=thermal(37%) energy=100
t=5512 A1 deposit critical=thermal(37%) energy=100
t=5672 A0 gather critical=thermal(37%) energy=100
t=5687 A1 gather critical=thermal(37%) energy=100
t=5692 A0 gather critical=thermal(37%) energy=99
t=5707 A1 gather critical=thermal(37%) energy=99
t=5713 A0 gather critical=thermal(37%) energy=98
t=5724 A1 gather critical=thermal(37%) energy=98
t=5735 A0 gather critical=thermal(36%) energy=97
t=5939 A1 noop critical=thermal(36%) energy=90
t=5942 A1 process critical=thermal(36%) energy=91
t=5954 A0 noop critical=thermal(36%) energy=91
t=5963 A0 process critical=thermal(36%) energy=92
t=5976 A1 deposit critical=thermal(36%) energy=95
t=5984 A1 process critical=power(37%) energy=96
t=5999 A0 deposit critical=power(37%) energy=97
t=6011 A0 process critical=power(37%) energy=99
t=6020 A1 deposit critical=power(37%) energy=100
t=6028 A1 process critical=power(37%) energy=100
t=6046 A0 deposit critical=power(37%) energy=100
t=6059 A0 process critical=power(37%) energy=100
t=6070 A1 deposit critical=power(36%) energy=100
t=6090 A0 deposit critical=power(36%) energy=100
t=6098 A0 process critical=power(36%) energy=100
t=6138 A0 deposit critical=power(36%) energy=100
t=6271 A1 gather critical=power(35%) energy=100
t=6296 A1 gather critical=power(35%) energy=100
t=6314 A1 gather critical=power(35%) energy=99
t=6331 A0 gather critical=power(34%) energy=100
t=6345 A1 gather critical=power(34%) energy=99
t=6348 A0 gather critical=power(34%) energy=100
t=6384 A0 gather critical=power(34%) energy=99
t=6401 A0 gather critical=power(34%) energy=99
t=6598 A1 noop critical=power(32%) energy=91
t=6607 A1 process critical=power(32%) energy=92
t=6643 A1 deposit critical=power(32%) energy=97
t=6646 A0 noop critical=power(35%) energy=90
t=6657 A1 process critical=power(35%) energy=99
t=6667 A0 process critical=power(35%) energy=93
t=6688 A1 deposit critical=power(35%) energy=100
t=6698 A1 process critical=power(35%) energy=100
t=6708 A0 deposit critical=power(35%) energy=99
t=6713 A0 process critical=power(36%) energy=100
t=6735 A1 deposit critical=power(36%) energy=100
t=6746 A1 process critical=power(37%) energy=100
t=6749 A0 deposit critical=power(37%) energy=100
t=6761 A0 process critical=power(38%) energy=100
t=6788 A1 deposit critical=power(38%) energy=100
t=6809 A0 deposit critical=power(39%) energy=100
t=6812 A0 process critical=power(40%) energy=100
t=6849 A0 deposit critical=power(39%) energy=100
t=6990 A1 gather critical=power(39%) energy=100
t=7014 A1 gather critical=power(39%) energy=100
t=7033 A1 gather critical=power(39%) energy=99
t=7051 A1 gather critical=power(39%) energy=99
t=7129 A0 gather critical=power(38%) energy=100
t=7151 A0 gather critical=power(38%) energy=99
t=7173 A0 gather critical=power(38%) energy=99
t=7190 A0 gather critical=power(38%) energy=98
t=7300 A1 noop critical=power(37%) energy=90
t=7301 A1 process critical=power(37%) energy=90
t=7339 A1 deposit critical=power(36%) energy=95
t=7345 A1 process critical=power(38%) energy=96
t=7380 A1 deposit critical=power(38%) energy=100
t=7388 A1 process critical=power(39%) energy=100
t=7422 A1 deposit critical=power(39%) energy=100
t=7433 A1 process critical=thermal(39%) energy=100
t=7468 A1 deposit critical=thermal(39%) energy=100
t=7571 A0 noop critical=thermal(39%) energy=90
t=7583 A0 process critical=thermal(39%) energy=92
t=7628 A0 deposit critical=thermal(38%) energy=98
t=7638 A0 process critical=biofilter(39%) energy=100
t=7646 A1 gather critical=biofilter(39%) energy=100
t=7664 A1 gather critical=power(39%) energy=99
t=7670 A0 deposit critical=power(39%) energy=100
t=7678 A0 process critical=power(39%) energy=100
t=7689 A1 gather critical=power(39%) energy=98
t=7711 A0 deposit critical=power(38%) energy=100
t=7714 A1 gather critical=power(38%) energy=97
t=7721 A0 process critical=power(38%) energy=100
t=7762 A0 deposit critical=power(38%) energy=100
t=7925 A1 noop critical=power(37%) energy=90
t=7933 A1 process critical=power(37%) energy=91
t=7973 A0 gather critical=power(36%) energy=100
t=7975 A1 deposit critical=power(36%) energy=97
t=7985 A1 process critical=power(36%) energy=99
t=7995 A0 gather critical=power(36%) energy=100
t=8022 A1 deposit critical=power(36%) energy=100
t=8028 A0 gather critical=power(36%) energy=99
t=8037 A1 process critical=power(36%) energy=100
t=8047 A0 gather critical=power(36%) energy=99
t=8073 A1 deposit critical=power(35%) energy=100
t=8083 A1 process critical=power(35%) energy=100
t=8115 A1 deposit critical=power(35%) energy=100
t=8289 A0 noop critical=power(34%) energy=90
t=8299 A0 process critical=power(34%) energy=92
t=8322 A1 gather critical=power(33%) energy=100
t=8331 A0 deposit critical=power(33%) energy=96
t=8338 A0 process critical=power(35%) energy=97
t=8343 A1 gather critical=power(35%) energy=100
t=8366 A1 gather critical=power(35%) energy=99
t=8377 A0 deposit critical=power(35%) energy=100
t=8382 A0 process critical=power(36%) energy=100
t=8391 A1 gather critical=power(36%) energy=99
t=8428 A0 deposit critical=power(36%) energy=100
t=8437 A0 process critical=power(37%) energy=100
t=8474 A0 deposit critical=power(36%) energy=100
t=8644 A1 noop critical=power(36%) energy=90
t=8649 A1 process critical=power(36%) energy=91
t=8673 A0 gather critical=power(36%) energy=100
t=8680 A1 deposit critical=power(36%) energy=95
t=8690 A1 process critical=power(37%) energy=96
t=8693 A0 gather critical=power(36%) energy=100
t=8718 A0 gather critical=power(36%) energy=99
t=8723 A1 deposit critical=power(36%) energy=100
t=8729 A1 process critical=biofilter(37%) energy=100
t=8735 A0 gather critical=biofilter(37%) energy=99
t=8766 A1 deposit critical=biofilter(37%) energy=100
t=8771 A1 process critical=biofilter(37%) energy=100
t=8809 A1 deposit critical=biofilter(37%) energy=100
t=8978 A0 noop critical=biofilter(37%) energy=90
t=8990 A0 process critical=biofilter(36%) energy=92
t=9022 A0 deposit critical=biofilter(36%) energy=96
t=9037 A0 process critical=biofilter(36%) energy=98
t=9077 A0 deposit critical=biofilter(36%) energy=100
t=9084 A0 process critical=biofilter(36%) energy=100
t=9098 A1 gather critical=biofilter(36%) energy=100
t=9129 A0 deposit critical=biofilter(36%) energy=100
t=9138 A1 gather critical=biofilter(36%) energy=99
t=9151 A0 process critical=biofilter(36%) energy=100
t=9156 A1 gather critical=biofilter(36%) energy=99
t=9172 A1 gather critical=biofilter(36%) energy=98
t=9183 A0 deposit critical=biofilter(36%) energy=100
t=9465 A0 gather critical=biofilter(36%) energy=100
t=9483 A0 gather critical=biofilter(36%) energy=99
t=9506 A0 gather critical=biofilter(36%) energy=99
t=9527 A0 gather critical=biofilter(36%) energy=98
t=9553 A1 noop critical=biofilter(36%) energy=91
t=9557 A1 process critical=biofilter(36%) energy=92
t=9597 A1 deposit critical=biofilter(35%) energy=97
t=9610 A1 process critical=power(36%) energy=99
t=9644 A1 deposit critical=power(36%) energy=100
t=9653 A1 process critical=power(36%) energy=100
t=9693 A1 deposit critical=power(35%) energy=100
t=9704 A1 process critical=power(35%) energy=100
t=9735 A1 deposit critical=power(35%) energy=100
t=9891 A0 noop critical=power(34%) energy=90
t=9900 A0 process critical=power(34%) energy=92
t=9936 A1 gather critical=power(34%) energy=100
t=9948 A0 deposit critical=power(33%) energy=98
t=9949 A0 process critical=power(33%) energy=98
t=9961 A1 gather critical=power(33%) energy=100
t=9988 A1 gather critical=power(33%) energy=99
t=9993 A0 deposit critical=power(33%) energy=100
t=10001 A0 process critical=power(33%) energy=100
t=10009 A1 gather critical=power(33%) energy=99
t=10035 A0 deposit critical=power(33%) energy=100
t=10046 A0 process critical=power(33%) energy=100
t=10083 A0 deposit critical=power(32%) energy=100
t=10266 A1 noop critical=power(31%) energy=90
t=10277 A1 process critical=power(31%) energy=92
t=10280 A0 gather critical=power(31%) energy=100
t=10305 A0 gather critical=power(31%) energy=100
t=10312 A1 deposit critical=power(31%) energy=96
t=10318 A1 process critical=power(34%) energy=97
t=10330 A0 gather critical=power(33%) energy=99
t=10349 A1 deposit critical=power(33%) energy=100
t=10358 A0 gather critical=power(34%) energy=99
t=10363 A1 process critical=power(34%) energy=100
t=10398 A1 deposit critical=power(34%) energy=100
t=10405 A1 process critical=power(35%) energy=100
t=10441 A1 deposit critical=power(35%) energy=100
t=10613 A0 noop critical=power(34%) energy=91
t=10620 A0 process critical=power(34%) energy=92
t=10638 A1 gather critical=power(34%) energy=100
t=10652 A0 deposit critical=power(34%) energy=96
t=10664 A0 process critical=power(35%) energy=98
t=10675 A1 gather critical=power(35%) energy=100
t=10700 A1 gather critical=power(34%) energy=99
t=10702 A0 deposit critical=power(34%) energy=100
t=10703 A0 process critical=power(35%) energy=100
t=10720 A1 gather critical=power(35%) energy=99
t=10743 A0 deposit critical=power(35%) energy=100
t=10760 A0 process critical=power(36%) energy=100
t=10795 A0 deposit critical=power(36%) energy=100
t=10975 A1 noop critical=power(35%) energy=90
t=10989 A1 process critical=power(35%) energy=92
t=11003 A0 gather critical=power(35%) energy=100
t=11025 A1 deposit critical=power(35%) energy=97
t=11037 A0 gather critical=power(36%) energy=100
t=11050 A1 process critical=power(36%) energy=100
t=11058 A0 gather critical=power(36%) energy=99
t=11076 A0 gather critical=power(35%) energy=99
t=11086 A1 deposit critical=power(35%) energy=100
t=11094 A1 process critical=power(36%) energy=100
t=11131 A1 deposit critical=power(36%) energy=100
t=11135 A1 process critical=power(37%) energy=100
t=11167 A1 deposit critical=power(37%) energy=100
t=11323 A0 noop critical=power(36%) energy=90
t=11336 A0 process critical=power(36%) energy=92
t=11365 A1 gather critical=power(36%) energy=100
t=11370 A0 deposit critical=power(36%) energy=96
t=11378 A0 process critical=power(37%) energy=98
t=11410 A0 deposit critical=power(37%) energy=100
t=11417 A0 process critical=power(38%) energy=100
t=11455 A0 deposit critical=power(37%) energy=100
t=11464 A0 process critical=power(38%) energy=100
t=11504 A0 deposit critical=power(38%) energy=100
t=11606 A1 noop critical=power(38%) energy=91
t=11612 A1 process critical=power(38%) energy=92
t=11643 A1 deposit critical=power(38%) energy=96
t=11715 A0 gather critical=power(38%) energy=100
t=11739 A0 gather critical=power(38%) energy=100
t=11767 A0 gather critical=power(38%) energy=99
t=11793 A0 gather critical=power(38%) energy=99
t=11847 A1 gather critical=power(37%) energy=100
t=11868 A1 gather critical=power(37%) energy=100
t=11894 A1 gather critical=power(37%) energy=99
t=11913 A1 gather critical=power(37%) energy=99
t=12046 A0 noop critical=power(36%) energy=91
t=12062 A0 process critical=power(36%) energy=94
t=12101 A0 deposit critical=power(35%) energy=99
t=12109 A0 process critical=power(36%) energy=100
t=12140 A0 deposit critical=power(36%) energy=100
t=12148 A0 process critical=power(37%) energy=100
t=12169 A1 noop critical=power(37%) energy=92
t=12170 A1 process critical=power(37%) energy=92
t=12179 A0 deposit critical=power(37%) energy=100
t=12186 A0 process critical=thermal(37%) energy=100
t=12206 A1 deposit critical=thermal(37%) energy=97
t=12215 A1 process critical=thermal(37%) energy=98
t=12221 A0 deposit critical=thermal(37%) energy=100
t=12249 A1 deposit critical=thermal(37%) energy=100
t=12254 A1 process critical=thermal(37%) energy=100
t=12287 A1 deposit critical=thermal(37%) energy=100
t=12292 A1 process critical=thermal(37%) energy=100
t=12327 A1 deposit critical=thermal(37%) energy=100
t=12396 A0 gather critical=thermal(37%) energy=100
t=12427 A0 gather critical=thermal(36%) energy=99
t=12448 A0 gather critical=thermal(36%) energy=98
t=12465 A0 gather critical=thermal(36%) energy=97
t=12509 A1 gather critical=thermal(36%) energy=100
t=12531 A1 gather critical=thermal(36%) energy=99
t=12556 A1 gather critical=thermal(36%) energy=98
t=12574 A1 gather critical=thermal(36%) energy=97
t=12676 A0 noop critical=thermal(35%) energy=90
t=12686 A0 process critical=thermal(35%) energy=92
t=12721 A0 deposit critical=thermal(35%) energy=96
t=12728 A0 process critical=thermal(37%) energy=97
t=12760 A0 deposit critical=thermal(37%) energy=100
t=12761 A0 process critical=power(38%) energy=100
t=12791 A1 noop critical=power(38%) energy=90
t=12794 A0 deposit critical=power(38%) energy=100
t=12802 A1 process critical=power(38%) energy=92
t=12808 A0 process critical=power(38%) energy=100
t=12837 A1 deposit critical=power(37%) energy=96
t=12843 A1 process critical=power(37%) energy=97
t=12847 A0 deposit critical=power(37%) energy=100
t=12884 A1 deposit critical=power(37%) energy=100
t=12896 A1 process critical=power(37%) energy=100
t=12933 A1 deposit critical=power(37%) energy=100
t=12947 A1 process critical=power(36%) energy=100
t=12979 A1 deposit critical=power(36%) energy=100
t=13041 A0 gather critical=power(36%) energy=100
t=13065 A0 gather critical=power(36%) energy=100
t=13190 A1 gather critical=power(35%) energy=100
t=13207 A1 gather critical=power(34%) energy=100
t=13225 A1 gather critical=power(34%) energy=99
t=13301 A0 noop critical=power(34%) energy=90
t=13307 A0 process critical=power(34%) energy=91
t=13344 A0 deposit critical=power(33%) energy=96
t=13362 A0 process critical=power(36%) energy=98
t=13393 A0 deposit critical=power(36%) energy=100
t=13465 A1 noop critical=power(36%) energy=90
t=13478 A1 process critical=power(36%) energy=92
t=13512 A1 deposit critical=power(36%) energy=97
t=13520 A1 process critical=power(37%) energy=98
t=13551 A1 deposit critical=power(37%) energy=100
t=13559 A1 process critical=power(38%) energy=100
t=13595 A0 gather critical=power(37%) energy=100
t=13607 A1 deposit critical=power(37%) energy=100
t=13624 A0 gather critical=power(38%) energy=100
t=13650 A0 gather critical=power(38%) energy=99
t=13669 A0 gather critical=power(38%) energy=99
t=13817 A1 gather critical=power(37%) energy=100
t=13923 A0 noop critical=power(36%) energy=91
t=13933 A0 process critical=power(36%) energy=92
t=13970 A0 deposit critical=power(35%) energy=97
t=13979 A0 process critical=power(36%) energy=99
t=14018 A0 deposit critical=power(36%) energy=100
t=14020 A0 process critical=power(37%) energy=100
t=14054 A1 noop critical=power(37%) energy=91
t=14069 A0 deposit critical=power(37%) energy=100
t=14075 A1 process critical=power(37%) energy=94
t=14084 A0 process critical=power(37%) energy=100
t=14115 A1 deposit critical=power(37%) energy=99
t=14123 A0 deposit critical=power(38%) energy=100
t=14328 A1 gather critical=power(37%) energy=100
t=14332 A0 gather critical=power(37%) energy=100
t=14345 A1 gather critical=power(37%) energy=100
t=14349 A0 gather critical=power(37%) energy=100
t=14370 A1 gather critical=power(37%) energy=99
t=14378 A0 gather critical=power(37%) energy=99
t=14389 A1 gather critical=power(37%) energy=99
t=14402 A0 gather critical=power(37%) energy=99
t=14648 A1 noop critical=power(35%) energy=91
t=14661 A0 noop critical=power(35%) energy=91
t=14668 A1 process critical=power(35%) energy=94
t=14681 A0 process critical=power(35%) energy=94
t=14700 A1 deposit critical=power(34%) energy=99
t=14705 A1 process critical=power(35%) energy=99
t=14720 A0 deposit critical=power(35%) energy=99
t=14735 A0 process critical=power(36%) energy=100
t=14746 A1 deposit critical=power(36%) energy=100
t=14755 A1 process critical=thermal(37%) energy=100
t=14766 A0 deposit critical=thermal(37%) energy=100
t=14777 A0 process critical=thermal(37%) energy=100
t=14787 A1 deposit critical=thermal(37%) energy=100
t=14792 A1 process critical=thermal(37%) energy=100
t=14824 A0 deposit critical=thermal(36%) energy=100
t=14835 A1 deposit critical=thermal(36%) energy=100
t=14843 A0 process critical=thermal(36%) energy=100
t=14886 A0 deposit critical=thermal(36%) energy=100
t=15018 A1 gather critical=thermal(36%) energy=100
t=15043 A1 gather critical=thermal(36%) energy=99
t=15063 A0 gather critical=thermal(36%) energy=100
t=15074 A1 gather critical=thermal(35%) energy=98
t=15086 A0 gather critical=thermal(35%) energy=99
t=15095 A1 gather critical=thermal(35%) energy=97
t=15284 A0 noop critical=thermal(35%) energy=90
t=15291 A0 process critical=thermal(35%) energy=91
t=15313 A1 noop critical=thermal(35%) energy=91
t=15323 A1 process critical=thermal(35%) energy=93
t=15331 A0 deposit critical=thermal(35%) energy=96
t=15338 A0 process critical=thermal(35%) energy=97
t=15359 A1 deposit critical=thermal(35%) energy=98
t=15364 A1 process critical=power(37%) energy=98
t=15379 A0 deposit critical=power(37%) energy=100
t=15398 A1 deposit critical=power(37%) energy=100
t=15399 A1 process critical=power(37%) energy=100
t=15439 A1 deposit critical=power(37%) energy=100
t=15448 A1 process critical=power(36%) energy=100
t=15483 A1 deposit critical=power(36%) energy=100
t=15589 A0 gather critical=power(35%) energy=100
t=15612 A0 gather critical=power(35%) energy=100
t=15634 A0 gather critical=power(35%) energy=99
t=15655 A0 gather critical=power(35%) energy=99
t=15690 A1 gather critical=power(35%) energy=100
t=15708 A1 gather critical=power(34%) energy=100
t=15735 A1 gather critical=power(34%) energy=99
t=15755 A1 gather critical=power(34%) energy=99
t=15925 A0 noop critical=power(33%) energy=93
t=15932 A0 process critical=power(33%) energy=94
t=15964 A0 deposit critical=power(32%) energy=98
t=15972 A0 process critical=power(35%) energy=99
t=16000 A1 noop critical=power(35%) energy=90
t=16005 A1 process critical=power(35%) energy=91
t=16011 A0 deposit critical=power(35%) energy=100
t=16015 A0 process critical=power(36%) energy=100
t=16045 A1 deposit critical=power(36%) energy=96
t=16058 A0 deposit critical=power(37%) energy=100
t=16071 A1 process critical=biofilter(37%) energy=100
t=16078 A0 process critical=biofilter(37%) energy=100
t=16108 A1 deposit critical=power(37%) energy=100
t=16118 A0 deposit critical=biofilter(37%) energy=100
t=16126 A1 process critical=biofilter(37%) energy=100
t=16163 A1 deposit critical=biofilter(37%) energy=100
t=16164 A1 process critical=biofilter(37%) energy=100
t=16199 A1 deposit critical=biofilter(37%) energy=100
t=16404 A0 gather critical=biofilter(37%) energy=100
t=16425 A0 gather critical=biofilter(37%) energy=99
t=16443 A0 gather critical=biofilter(37%) energy=99
t=16461 A0 gather critical=biofilter(37%) energy=98
t=16481 A1 gather critical=biofilter(37%) energy=100
t=16499 A1 gather critical=biofilter(37%) energy=99
t=16529 A1 gather critical=biofilter(36%) energy=99
t=16550 A1 gather critical=biofilter(36%) energy=98
t=16832 A0 noop critical=power(35%) energy=90
t=16840 A0 process critical=power(35%) energy=91
t=16879 A0 deposit critical=power(35%) energy=96
t=16885 A0 process critical=power(35%) energy=97
t=16919 A1 noop critical=power(35%) energy=91
t=16922 A0 deposit critical=power(35%) energy=100
t=16934 A1 process critical=power(35%) energy=93
t=16941 A0 process critical=power(35%) energy=100
t=16975 A1 deposit critical=power(34%) energy=99
t=16982 A0 deposit critical=power(34%) energy=100
t=16991 A1 process critical=power(34%) energy=100
t=16992 A0 process critical=power(34%) energy=100
t=17026 A1 deposit critical=power(34%) energy=100
t=17031 A0 deposit critical=power(34%) energy=100
t=17032 A1 process critical=power(34%) energy=100
t=17064 A1 deposit critical=power(34%) energy=100
t=17075 A1 process critical=power(33%) energy=100
t=17109 A1 deposit critical=power(33%) energy=100
t=17241 A0 gather critical=power(32%) energy=100
t=17260 A0 gather critical=power(32%) energy=100
t=17307 A1 gather critical=power(32%) energy=100
t=17329 A1 gather critical=power(31%) energy=100
t=17346 A1 gather critical=power(31%) energy=99
t=17370 A1 gather critical=power(31%) energy=99
t=17499 A0 noop critical=power(30%) energy=90
t=17505 A0 process critical=power(30%) energy=91
t=17536 A0 deposit critical=power(30%) energy=95
t=17542 A0 process critical=power(33%) energy=96
t=17575 A0 deposit critical=power(32%) energy=100
t=17612 A1 noop critical=thermal(33%) energy=90
t=17621 A1 process critical=thermal(33%) energy=91
t=17655 A1 deposit critical=thermal(33%) energy=96
t=17665 A1 process critical=thermal(33%) energy=97
t=17707 A1 deposit critical=thermal(33%) energy=100
t=17713 A1 process critical=thermal(33%) energy=100
t=17747 A1 deposit critical=thermal(32%) energy=100
t=17749 A1 process critical=thermal(32%) energy=100
t=17759 A0 gather critical=thermal(32%) energy=100
t=17787 A0 gather critical=thermal(32%) energy=99
t=17795 A1 deposit critical=thermal(32%) energy=100
t=17815 A0 gather critical=thermal(32%) energy=98
t=17834 A0 gather critical=thermal(32%) energy=97
t=17974 A1 gather critical=thermal(32%) energy=100
t=17992 A1 gather critical=thermal(32%) energy=99
