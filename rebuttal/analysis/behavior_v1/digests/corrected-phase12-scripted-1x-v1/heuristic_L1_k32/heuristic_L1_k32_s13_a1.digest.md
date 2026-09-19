## H. HEADER
t=0-17760 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k32/s13_a1 controller=heuristic condition=heuristic_L1_k32 config=level1_1x arm=k32 K=32 jitter_cv=0.5 seed=13
t=0-17760 outcome=loss survival=17760/18000 realized_gap=42.03 cv=0.88 dispatches=423 log_steps=367 deposits(bin)=112
t=0-17760 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-17760 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-17760 digest_version=1.1 est_tokens=6529 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=9 B=17 (OBS t=2025) I=100.0
t=3600 20% T=21 P=21 B=16 (OBS t=3501) I=100.0
t=5400 30% T=13 P=29 B=26 (OBS t=5532) I=100.0
t=7200 40% T=17 P=17 B=24 (OBS t=7000) I=100.0
t=9000 50% T=17 P=10 B=20 (OBS t=9001) I=100.0
t=10800 60% T=15 P=8 B=17 (OBS t=11031) I=100.0
t=12600 70% T=9 P=7 B=14 (OBS t=12527) I=100.0
t=14400 80% T=11 P=0 B=11 (OBS t=14519) I=85.8
t=16200 90% T=5 P=1 B=8 (OBS t=16010) I=52.2
t=1 thermal first <= 25% (controller critical= readout)
t=856 power first <= 25% (controller critical= readout)
t=1926 power first <= 10% (controller critical= readout)
t=2285 biofilter first <= 25% (controller critical= readout)
t=12790 thermal first <= 10% (controller critical= readout)
t=14212 power first <= 0% (controller critical= readout)
t=14259 integrity first < 100 (99.90)
t=17760 integrity floor 0.00
t=17760 DEATH killing lane (last critical readout): power (0% at t=17718)

## T. TRIP/CYCLE TABLE
t=21-1251 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 415t in 5 spans
t=1251-2520 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 454t in 5 spans
t=2520-4042 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 552t in 5 spans
t=4042-5298 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 421t in 5 spans
t=5298-6583 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 428t in 5 spans
t=6583-7899 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 578t in 5 spans
t=7899-9271 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 455t in 5 spans
t=9271-10490 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 390t in 5 spans
t=10490-11801 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 381t in 4 spans
t=11801-13067 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 400t in 5 spans
t=13067-14137 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 348t in 4 spans
t=14137-15298 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 439t in 4 spans
t=15298-16502 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 306t in 4 spans
t=16502-17758 A0.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 325t in 5 spans
t=17758-17760 A0.C15 Z0>? ?t | ABORTED no gather
t=0-17760 A0 SUMMARY cycles=15 gathers/trip={0: 1, 4: 14} zone_lanes={'T': 20, 'P': 32, 'B/T': 4} mean_cycle=1183t idle=5892t (33.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 56, 'noop': 14, 'process': 56, 'deposit': 56}
t=52-1313 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 434t in 5 spans
t=1313-2596 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 408t in 4 spans
t=2596-4089 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 496t in 4 spans
t=4089-5385 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 453t in 5 spans
t=5385-6654 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 465t in 5 spans
t=6654-7932 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 570t in 5 spans
t=7932-9335 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 481t in 5 spans
t=9335-10443 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 359t in 4 spans
t=10443-11758 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 396t in 5 spans
t=11758-12963 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 421t in 5 spans
t=12963-14006 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 295t in 3 spans
t=14006-15248 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 428t in 4 spans
t=15248-16440 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 339t in 5 spans
t=16440-17496 A1.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 3 spans
t=17496-17760 A1.C15 Z0>Z3 150t | gather x1 Z3(P)
t=0-17760 A1 SUMMARY cycles=15 gathers/trip={1: 1, 4: 14} zone_lanes={'T': 24, 'P': 29, 'B/T': 4} mean_cycle=1181t idle=5841t (32.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 57, 'noop': 14, 'process': 56, 'deposit': 56}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=14212 E.2 power at 0% (offline) per controller critical= readout | agents: A0 route>Z3 move, A1 Z3 noop
t=14259-14736 E.3 integrity 100.0->52.2 (declining)
t=17238-17760 E.4 integrity 52.2->0.0 (declining, until end)
t=17760 E.5 end of metrics log outcome=loss
t=17119-17760 TERMINAL SEGMENT (last 15 logged steps):
t=17119 A1 process critical=power(1%) energy=100
t=17140 A0 process critical=power(1%) energy=98
t=17176 A1 deposit critical=power(0%) energy=100
t=17194 A0 deposit critical=power(0%) energy=100
t=17200 A1 process critical=power(0%) energy=100
t=17230 A0 process critical=power(0%) energy=100
t=17287 A1 deposit critical=power(0%) energy=100
t=17308 A0 deposit critical=power(0%) energy=100
t=17343 A1 process critical=power(0%) energy=100
t=17372 A0 process critical=power(0%) energy=100
t=17464 A1 deposit critical=power(0%) energy=100
t=17536 A0 deposit critical=power(0%) energy=100
t=17568 A0 process critical=power(0%) energy=100
t=17691 A0 deposit critical=power(0%) energy=100
t=17718 A1 gather critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=32 {'noop': 4, 'process': 11, 'deposit': 9, 'gather': 8} bin_action_starts=23 | per-agent A0:17 A1:15
t=3600-5400 log_steps=38 {'deposit': 15, 'process': 13, 'gather': 8, 'noop': 2} bin_action_starts=27 | per-agent A0:18 A1:20
t=5400-7200 log_steps=35 {'gather': 16, 'noop': 3, 'process': 8, 'deposit': 8} bin_action_starts=30 | per-agent A0:18 A1:17
t=7200-9000 log_steps=35 {'noop': 3, 'process': 13, 'deposit': 11, 'gather': 8} bin_action_starts=25 | per-agent A0:18 A1:17
t=9000-10800 log_steps=39 {'deposit': 13, 'process': 11, 'gather': 13, 'noop': 2} bin_action_starts=30 | per-agent A0:18 A1:21
t=10800-12600 log_steps=35 {'gather': 11, 'noop': 4, 'process': 11, 'deposit': 9} bin_action_starts=28 | per-agent A0:17 A1:18
t=12600-14400 log_steps=44 {'deposit': 15, 'process': 13, 'gather': 14, 'noop': 2} bin_action_starts=34 | per-agent A0:22 A1:22
t=14400-16200 log_steps=38 {'gather': 10, 'noop': 4, 'process': 13, 'deposit': 11} bin_action_starts=28 | per-agent A0:19 A1:19
t=16200-18000 log_steps=35 {'deposit': 13, 'process': 11, 'gather': 9, 'noop': 2} bin_action_starts=26 | per-agent A0:18 A1:17
t=0-17760 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 5000:1 7000:1 12000:1 13000:1 16000:1 17000:1
t=0-17760 gathers in a zone not serving the critical lane at dispatch: 4/113

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=32 A1 move_to critical=thermal(20%) energy=100
t=191 A0 gather critical=thermal(19%) energy=100
t=230 A1 gather critical=thermal(19%) energy=100
t=271 A0 gather critical=thermal(19%) energy=99
t=302 A1 gather critical=thermal(19%) energy=99
t=326 A0 gather critical=thermal(19%) energy=98
t=347 A1 gather critical=thermal(19%) energy=98
t=377 A0 gather critical=thermal(19%) energy=97
t=404 A1 gather critical=thermal(18%) energy=97
t=696 A0 noop critical=thermal(17%) energy=97
t=739 A1 noop critical=thermal(17%) energy=97
t=744 A0 process critical=thermal(17%) energy=100
t=788 A1 process critical=thermal(17%) energy=100
t=797 A0 deposit critical=thermal(17%) energy=100
t=856 A0 process critical=power(18%) energy=100
t=879 A1 deposit critical=power(18%) energy=100
t=910 A1 process critical=power(18%) energy=100
t=973 A0 deposit critical=power(17%) energy=100
t=978 A1 deposit critical=power(17%) energy=100
t=1012 A0 process critical=power(17%) energy=100
t=1028 A1 process critical=power(17%) energy=100
t=1053 A0 deposit critical=power(17%) energy=100
t=1074 A0 process critical=power(16%) energy=100
t=1119 A1 deposit critical=power(16%) energy=100
t=1148 A0 deposit critical=power(16%) energy=100
t=1187 A1 process critical=power(16%) energy=100
t=1237 A1 deposit critical=power(15%) energy=100
t=1451 A0 gather critical=power(13%) energy=100
t=1474 A0 gather critical=power(13%) energy=100
t=1509 A1 gather critical=power(13%) energy=100
t=1547 A0 gather critical=power(13%) energy=99
t=1598 A1 gather critical=power(12%) energy=100
t=1630 A0 gather critical=power(12%) energy=99
t=1680 A1 gather critical=power(12%) energy=99
t=1721 A1 gather critical=power(11%) energy=99
t=1926 A0 noop critical=power(10%) energy=90
t=1972 A0 process critical=power(9%) energy=97
t=2025 A1 noop critical=power(9%) energy=95
t=2067 A0 deposit critical=power(8%) energy=100
t=2114 A1 process critical=power(11%) energy=100
t=2141 A0 process critical=power(11%) energy=100
t=2166 A1 deposit critical=power(11%) energy=100
t=2167 A1 process critical=power(14%) energy=100
t=2208 A0 deposit critical=power(13%) energy=100
t=2242 A1 deposit critical=power(16%) energy=100
t=2285 A0 process critical=biofilter(16%) energy=100
t=2288 A1 process critical=biofilter(16%) energy=100
t=2339 A0 deposit critical=biofilter(16%) energy=100
t=2343 A1 deposit critical=biofilter(16%) energy=100
t=2392 A0 process critical=biofilter(16%) energy=100
t=2446 A1 process critical=biofilter(16%) energy=100
t=2459 A0 deposit critical=biofilter(16%) energy=100
t=2562 A1 deposit critical=biofilter(16%) energy=100
t=2778 A0 gather critical=biofilter(15%) energy=100
t=2815 A0 gather critical=biofilter(15%) energy=99
t=2869 A1 gather critical=biofilter(15%) energy=100
t=2882 A0 gather critical=biofilter(15%) energy=99
t=2904 A1 gather critical=biofilter(15%) energy=99
t=2920 A0 gather critical=biofilter(15%) energy=98
t=2972 A1 gather critical=biofilter(15%) energy=99
t=3040 A1 gather critical=biofilter(15%) energy=98
t=3350 A0 noop critical=biofilter(14%) energy=91
t=3399 A0 process critical=biofilter(14%) energy=98
t=3435 A1 noop critical=biofilter(14%) energy=91
t=3463 A0 deposit critical=biofilter(14%) energy=100
t=3501 A1 process critical=biofilter(16%) energy=100
t=3589 A0 process critical=biofilter(16%) energy=100
t=3622 A1 deposit critical=biofilter(16%) energy=100
t=3664 A0 deposit critical=biofilter(18%) energy=100
t=3705 A1 process critical=power(19%) energy=100
t=3734 A0 process critical=power(19%) energy=100
t=3787 A1 deposit critical=power(19%) energy=100
t=3835 A0 deposit critical=power(18%) energy=100
t=3875 A1 process critical=power(18%) energy=100
t=3887 A0 process critical=power(18%) energy=100
t=3942 A1 deposit critical=power(17%) energy=100
t=3988 A0 deposit critical=power(17%) energy=100
t=4021 A1 process critical=power(17%) energy=100
t=4055 A1 deposit critical=power(17%) energy=100
t=4231 A0 gather critical=power(15%) energy=100
t=4285 A1 gather critical=power(15%) energy=100
t=4303 A0 gather critical=power(15%) energy=100
t=4334 A1 gather critical=power(14%) energy=100
t=4390 A0 gather critical=power(14%) energy=99
t=4429 A1 gather critical=power(14%) energy=99
t=4451 A0 gather critical=power(13%) energy=99
t=4470 A1 gather critical=power(13%) energy=99
t=4737 A0 noop critical=power(11%) energy=93
t=4792 A1 noop critical=power(11%) energy=96
t=4838 A0 process critical=power(10%) energy=100
t=4869 A1 process critical=power(10%) energy=100
t=4900 A0 deposit critical=power(10%) energy=100
t=4934 A1 deposit critical=power(13%) energy=100
t=4956 A0 process critical=power(15%) energy=100
t=4968 A1 process critical=power(15%) energy=100
t=5002 A0 deposit critical=power(15%) energy=100
t=5027 A1 deposit critical=thermal(15%) energy=100
t=5070 A0 process critical=thermal(15%) energy=100
t=5094 A1 process critical=thermal(15%) energy=100
t=5129 A0 deposit critical=thermal(15%) energy=100
t=5166 A1 deposit critical=thermal(15%) energy=100
t=5192 A0 process critical=thermal(15%) energy=100
t=5229 A1 process critical=thermal(14%) energy=100
t=5251 A0 deposit critical=thermal(14%) energy=100
t=5325 A1 deposit critical=thermal(14%) energy=100
t=5465 A0 gather critical=thermal(14%) energy=100
t=5532 A1 gather critical=thermal(13%) energy=100
t=5533 A0 gather critical=thermal(13%) energy=99
t=5584 A1 gather critical=thermal(13%) energy=99
t=5621 A0 gather critical=thermal(13%) energy=98
t=5673 A1 gather critical=thermal(13%) energy=98
t=5726 A0 gather critical=thermal(13%) energy=97
t=5743 A1 gather critical=thermal(12%) energy=97
t=6015 A0 noop critical=thermal(11%) energy=92
t=6049 A1 noop critical=thermal(11%) energy=94
t=6065 A0 process critical=thermal(11%) energy=100
t=6121 A1 process critical=thermal(11%) energy=100
t=6159 A0 deposit critical=thermal(11%) energy=100
t=6216 A1 deposit critical=thermal(13%) energy=100
t=6229 A0 process critical=thermal(14%) energy=100
t=6230 A1 process critical=thermal(14%) energy=100
t=6272 A0 deposit critical=thermal(13%) energy=100
t=6312 A1 deposit critical=thermal(14%) energy=100
t=6322 A0 process critical=thermal(15%) energy=100
t=6333 A1 process critical=thermal(15%) energy=100
t=6371 A0 deposit critical=thermal(15%) energy=100
t=6398 A1 deposit critical=thermal(16%) energy=100
t=6443 A0 process critical=thermal(17%) energy=100
t=6490 A1 process critical=thermal(17%) energy=100
t=6530 A0 deposit critical=thermal(17%) energy=100
t=6544 A1 deposit critical=thermal(17%) energy=100
t=6739 A0 gather critical=thermal(18%) energy=100
t=6772 A0 gather critical=thermal(18%) energy=99
t=6803 A1 gather critical=thermal(17%) energy=100
t=6827 A0 gather critical=thermal(17%) energy=98
t=6852 A1 gather critical=thermal(17%) energy=99
t=6853 A0 gather critical=thermal(17%) energy=97
t=6914 A1 gather critical=thermal(17%) energy=98
t=6958 A1 gather critical=thermal(17%) energy=97
t=7181 A0 noop critical=power(16%) energy=96
t=7222 A1 noop critical=power(15%) energy=94
t=7272 A0 process critical=power(15%) energy=100
t=7304 A1 process critical=power(15%) energy=100
t=7333 A0 deposit critical=power(14%) energy=100
t=7393 A0 process critical=power(14%) energy=100
t=7424 A1 deposit critical=power(14%) energy=100
t=7456 A0 deposit critical=power(13%) energy=100
t=7500 A1 process critical=power(13%) energy=100
t=7534 A0 process critical=power(13%) energy=100
t=7547 A1 deposit critical=power(13%) energy=100
t=7612 A1 process critical=power(12%) energy=100
t=7645 A0 deposit critical=power(12%) energy=100
t=7708 A1 deposit critical=power(11%) energy=100
t=7750 A0 process critical=power(11%) energy=100
t=7769 A1 process critical=power(11%) energy=100
t=7828 A0 deposit critical=power(10%) energy=100
t=7859 A1 deposit critical=power(10%) energy=100
t=8109 A0 gather critical=power(8%) energy=100
t=8160 A1 gather critical=power(8%) energy=100
t=8221 A0 gather critical=power(7%) energy=100
t=8259 A1 gather critical=power(7%) energy=100
t=8294 A0 gather critical=power(7%) energy=99
t=8333 A1 gather critical=power(6%) energy=99
t=8353 A0 gather critical=power(6%) energy=99
t=8378 A1 gather critical=power(6%) energy=99
t=8676 A0 noop critical=power(4%) energy=94
t=8714 A1 noop critical=power(3%) energy=97
t=8739 A0 process critical=power(3%) energy=100
t=8776 A1 process critical=power(3%) energy=100
t=8800 A0 deposit critical=power(3%) energy=100
t=8850 A0 process critical=power(5%) energy=100
t=8888 A1 deposit critical=power(5%) energy=100
t=8931 A0 deposit critical=power(8%) energy=100
t=8957 A1 process critical=power(10%) energy=100
t=8967 A0 process critical=power(10%) energy=100
t=9001 A1 deposit critical=power(10%) energy=100
t=9034 A0 deposit critical=power(13%) energy=100
t=9086 A1 process critical=power(15%) energy=100
t=9135 A0 process critical=power(15%) energy=100
t=9168 A1 deposit critical=power(15%) energy=100
t=9201 A0 deposit critical=power(15%) energy=100
t=9218 A1 process critical=power(16%) energy=100
t=9288 A1 deposit critical=power(16%) energy=100
t=9465 A0 gather critical=power(15%) energy=100
t=9518 A1 gather critical=power(15%) energy=100
t=9577 A0 gather critical=power(14%) energy=100
t=9597 A1 gather critical=power(14%) energy=99
t=9641 A0 gather critical=power(14%) energy=99
t=9652 A1 gather critical=power(14%) energy=98
t=9680 A0 gather critical=power(14%) energy=99
t=9689 A1 gather critical=power(14%) energy=97
t=9930 A1 noop critical=power(12%) energy=90
t=9960 A0 noop critical=power(11%) energy=94
t=10003 A1 process critical=power(11%) energy=100
t=10024 A0 process critical=power(11%) energy=100
t=10063 A1 deposit critical=power(11%) energy=100
t=10078 A0 deposit critical=power(10%) energy=100
t=10095 A1 process critical=power(12%) energy=100
t=10120 A0 process critical=power(12%) energy=100
t=10168 A1 deposit critical=power(12%) energy=100
t=10193 A0 deposit critical=power(12%) energy=100
t=10239 A1 process critical=power(12%) energy=100
t=10267 A0 process critical=power(12%) energy=100
t=10282 A1 deposit critical=power(12%) energy=100
t=10283 A1 process critical=power(12%) energy=100
t=10309 A0 deposit critical=power(12%) energy=100
t=10327 A0 process critical=power(12%) energy=100
t=10375 A1 deposit critical=power(12%) energy=100
t=10416 A0 deposit critical=power(12%) energy=100
t=10638 A1 gather critical=power(11%) energy=100
t=10675 A0 gather critical=power(11%) energy=100
t=10716 A1 gather critical=power(10%) energy=100
t=10759 A0 gather critical=power(10%) energy=100
t=10778 A1 gather critical=power(10%) energy=99
t=10850 A0 gather critical=power(9%) energy=99
t=10892 A1 gather critical=power(9%) energy=99
t=10960 A0 gather critical=power(8%) energy=99
t=11222 A1 noop critical=power(6%) energy=91
t=11260 A0 noop critical=power(6%) energy=91
t=11294 A1 process critical=power(6%) energy=100
t=11335 A0 process critical=power(5%) energy=100
t=11392 A1 deposit critical=power(5%) energy=100
t=11426 A0 deposit critical=power(7%) energy=100
t=11469 A1 process critical=power(7%) energy=100
t=11505 A0 process critical=power(7%) energy=100
t=11507 A1 deposit critical=power(7%) energy=100
t=11526 A1 process critical=power(8%) energy=100
t=11544 A0 deposit critical=power(8%) energy=100
t=11555 A0 process critical=power(9%) energy=100
t=11578 A1 deposit critical=power(8%) energy=100
t=11583 A1 process critical=power(9%) energy=100
t=11621 A0 deposit critical=power(9%) energy=100
t=11646 A1 deposit critical=power(10%) energy=100
t=11699 A0 process critical=power(10%) energy=100
t=11751 A0 deposit critical=power(10%) energy=100
t=11939 A1 gather critical=power(10%) energy=100
t=11967 A1 gather critical=power(9%) energy=100
t=12020 A0 gather critical=power(9%) energy=100
t=12021 A1 gather critical=power(9%) energy=99
t=12041 A0 gather critical=power(9%) energy=100
t=12068 A1 gather critical=power(9%) energy=99
t=12125 A0 gather critical=power(8%) energy=99
t=12221 A0 gather critical=power(7%) energy=99
t=12402 A1 noop critical=power(6%) energy=90
t=12438 A1 process critical=power(6%) energy=96
t=12488 A1 deposit critical=power(5%) energy=100
t=12527 A0 noop critical=power(7%) energy=95
t=12552 A1 process critical=power(7%) energy=100
t=12587 A0 process critical=power(6%) energy=100
t=12613 A1 deposit critical=power(6%) energy=100
t=12625 A1 process critical=power(7%) energy=100
t=12635 A0 deposit critical=power(7%) energy=100
t=12679 A0 process critical=power(8%) energy=100
t=12713 A1 deposit critical=power(7%) energy=100
t=12759 A0 deposit critical=power(8%) energy=100
t=12790 A1 process critical=thermal(8%) energy=100
t=12823 A0 process critical=thermal(8%) energy=100
t=12860 A1 deposit critical=thermal(8%) energy=100
t=12888 A0 deposit critical=thermal(8%) energy=100
t=12992 A0 process critical=thermal(7%) energy=100
t=13031 A0 deposit critical=thermal(7%) energy=100
t=13107 A1 gather critical=thermal(7%) energy=100
t=13158 A1 gather critical=thermal(7%) energy=99
t=13190 A1 gather critical=thermal(7%) energy=98
t=13222 A0 gather critical=thermal(6%) energy=100
t=13263 A1 gather critical=thermal(6%) energy=97
t=13298 A0 gather critical=thermal(6%) energy=99
t=13343 A0 gather critical=thermal(6%) energy=98
t=13395 A0 gather critical=thermal(6%) energy=97
t=13542 A1 noop critical=thermal(5%) energy=93
t=13553 A1 process critical=thermal(5%) energy=95
t=13587 A1 deposit critical=thermal(5%) energy=99
t=13601 A1 process critical=power(5%) energy=100
t=13628 A0 noop critical=power(5%) energy=91
t=13649 A0 process critical=power(5%) energy=94
t=13670 A1 deposit critical=power(5%) energy=100
t=13730 A1 process critical=power(4%) energy=100
t=13766 A0 deposit critical=power(4%) energy=100
t=13789 A1 deposit critical=power(4%) energy=100
t=13835 A0 process critical=power(3%) energy=100
t=13862 A1 process critical=power(3%) energy=100
t=13914 A0 deposit critical=power(3%) energy=100
t=13921 A1 deposit critical=power(3%) energy=100
t=13971 A0 process critical=power(2%) energy=100
t=14007 A0 deposit critical=power(2%) energy=100
t=14043 A0 process critical=power(2%) energy=100
t=14090 A0 deposit critical=power(1%) energy=100
t=14190 A1 gather critical=power(1%) energy=100
t=14212 A1 gather critical=power(0%) energy=100
t=14240 A1 gather critical=power(0%) energy=99
t=14273 A1 gather critical=power(0%) energy=99
t=14322 A0 gather critical=power(0%) energy=100
t=14355 A0 gather critical=power(0%) energy=100
t=14401 A0 gather critical=power(0%) energy=99
t=14437 A0 gather critical=power(0%) energy=99
t=14577 A1 noop critical=power(0%) energy=94
t=14592 A1 process critical=power(0%) energy=97
t=14706 A0 noop critical=power(0%) energy=92
t=14736 A1 deposit critical=power(0%) energy=100
t=14747 A0 process critical=power(3%) energy=98
t=14775 A1 process critical=power(3%) energy=100
t=14809 A0 deposit critical=power(2%) energy=100
t=14836 A1 deposit critical=power(3%) energy=100
t=14851 A0 process critical=power(5%) energy=100
t=14879 A1 process critical=power(5%) energy=100
t=14889 A0 deposit critical=power(5%) energy=100
t=14894 A0 process critical=power(6%) energy=100
t=14945 A1 deposit critical=power(5%) energy=100
t=15004 A0 deposit critical=power(6%) energy=100
t=15066 A1 process critical=power(6%) energy=100
t=15134 A0 process critical=power(6%) energy=100
t=15188 A1 deposit critical=power(5%) energy=100
t=15205 A0 deposit critical=power(6%) energy=100
t=15442 A1 gather critical=power(5%) energy=100
t=15482 A0 gather critical=power(5%) energy=100
t=15483 A1 gather critical=power(5%) energy=100
t=15533 A0 gather critical=power(5%) energy=100
t=15577 A1 gather critical=power(4%) energy=99
t=15596 A0 gather critical=power(4%) energy=99
t=15657 A1 gather critical=power(4%) energy=99
t=15696 A0 gather critical=power(3%) energy=99
t=15961 A1 noop critical=power(1%) energy=90
t=15990 A1 process critical=power(1%) energy=94
t=16037 A0 noop critical=power(1%) energy=93
t=16055 A1 deposit critical=power(0%) energy=100
t=16056 A0 process critical=power(2%) energy=96
t=16079 A1 process critical=power(2%) energy=100
t=16095 A0 deposit critical=power(2%) energy=100
t=16117 A0 process critical=power(3%) energy=100
t=16142 A1 deposit critical=power(3%) energy=100
t=16166 A1 process critical=power(4%) energy=100
t=16200 A0 deposit critical=power(3%) energy=100
t=16231 A1 deposit critical=power(4%) energy=100
t=16257 A0 process critical=thermal(4%) energy=100
t=16279 A1 process critical=thermal(4%) energy=100
t=16309 A0 deposit critical=thermal(4%) energy=100
t=16336 A1 deposit critical=thermal(4%) energy=100
t=16366 A0 process critical=thermal(4%) energy=100
t=16456 A0 deposit critical=thermal(3%) energy=100
t=16589 A1 gather critical=thermal(3%) energy=100
t=16614 A1 gather critical=thermal(3%) energy=99
t=16638 A1 gather critical=thermal(3%) energy=98
t=16678 A0 gather critical=thermal(2%) energy=100
t=16719 A1 gather critical=thermal(2%) energy=97
t=16723 A0 gather critical=thermal(2%) energy=99
t=16778 A0 gather critical=thermal(2%) energy=98
t=16845 A0 gather critical=thermal(2%) energy=97
t=16965 A1 noop critical=thermal(1%) energy=93
t=16989 A1 process critical=thermal(1%) energy=97
t=17063 A1 deposit critical=thermal(1%) energy=100
t=17095 A0 noop critical=power(1%) energy=92
t=17119 A1 process critical=power(1%) energy=100
t=17140 A0 process critical=power(1%) energy=98
t=17176 A1 deposit critical=power(0%) energy=100
t=17194 A0 deposit critical=power(0%) energy=100
t=17200 A1 process critical=power(0%) energy=100
t=17230 A0 process critical=power(0%) energy=100
t=17287 A1 deposit critical=power(0%) energy=100
t=17308 A0 deposit critical=power(0%) energy=100
t=17343 A1 process critical=power(0%) energy=100
t=17372 A0 process critical=power(0%) energy=100
t=17464 A1 deposit critical=power(0%) energy=100
t=17536 A0 deposit critical=power(0%) energy=100
t=17568 A0 process critical=power(0%) energy=100
t=17691 A0 deposit critical=power(0%) energy=100
t=17718 A1 gather critical=power(0%) energy=100
