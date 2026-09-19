## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k32/s30_a1 controller=heuristic condition=heuristic_L0_k32 config=level0_1x arm=k32 K=32 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=40.57 cv=0.82 dispatches=444 log_steps=386 deposits(bin)=116
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=6726 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=13 B=17 (OBS t=2000) I=100.0
t=3600 20% T=21 P=27 B=16 (OBS t=3509) I=100.0
t=5400 30% T=22 P=15 B=26 (OBS t=5532) I=100.0
t=7200 40% T=21 P=30 B=24 (OBS t=7011) I=100.0
t=9000 50% T=33 P=18 B=20 (OBS t=9013) I=100.0
t=10800 60% T=38 P=17 B=33 (OBS t=11026) I=100.0
t=12600 70% T=32 P=22 B=30 (OBS t=12535) I=100.0
t=14400 80% T=25 P=25 B=27 (OBS t=14506) I=100.0
t=16200 90% T=29 P=18 B=24 (OBS t=16034) I=100.0
t=18000 100% T=22 P=21 B=21 (OBS t=18015) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=899 biofilter first <= 25% (controller critical= readout)
t=1145 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1271 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 414t in 5 spans
t=1271-2352 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 288t in 5 spans
t=2352-3835 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 419t in 4 spans
t=3835-4864 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 281t in 3 spans
t=4864-5982 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 380t in 5 spans
t=5982-7144 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 390t in 5 spans
t=7144-8232 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 363t in 4 spans
t=8232-9641 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 361t in 5 spans
t=9641-11013 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 377t in 5 spans
t=11013-12280 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 500t in 5 spans
t=12280-13609 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 504t in 5 spans
t=13609-14911 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 396t in 5 spans
t=14911-15977 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 329t in 4 spans
t=15977-17062 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 402t in 5 spans
t=17062-18000 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x2 | deposit x1 | idle 52t in 1 spans
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'T': 20, 'P': 28, 'B/T': 12} mean_cycle=1199t idle=5456t (30.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 60, 'noop': 15, 'process': 58, 'deposit': 57}
t=40-1330 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 445t in 5 spans
t=1330-2443 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 227t in 3 spans
t=2443-3914 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 403t in 5 spans
t=3914-5002 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 347t in 4 spans
t=5002-6073 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 355t in 5 spans
t=6073-7197 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 377t in 5 spans
t=7197-8478 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 294t in 4 spans
t=8478-9583 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 337t in 4 spans
t=9583-10942 A1.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 380t in 5 spans
t=10942-12235 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 543t in 5 spans
t=12235-13475 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 454t in 4 spans
t=13475-14526 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 163t in 2 spans
t=14526-15668 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 376t in 5 spans
t=15668-16783 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 309t in 5 spans
t=16783-18000 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x3 | idle 494t in 4 spans
t=0-18000 A1 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'T': 16, 'P': 32, 'B/T': 12} mean_cycle=1197t idle=5504t (30.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 60, 'noop': 15, 'process': 60, 'deposit': 59}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17575-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17575 A1 deposit critical=power(19%) energy=100
t=17700 A1 process critical=power(20%) energy=100
t=17751 A1 deposit critical=power(20%) energy=100
t=17796 A1 process critical=power(21%) energy=100
t=17870 A0 noop critical=power(20%) energy=94
t=17911 A1 deposit critical=power(20%) energy=100
t=17922 A0 process critical=power(21%) energy=100
t=17956 A1 process critical=power(21%) energy=100
t=17969 A0 deposit critical=power(21%) energy=100
t=17975 A0 process critical=biofilter(21%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=31 | per-agent A0:18 A1:18
t=1800-3600 log_steps=34 {'noop': 4, 'process': 12, 'deposit': 10, 'gather': 8} bin_action_starts=25 | per-agent A0:17 A1:17
t=3600-5400 log_steps=44 {'deposit': 14, 'process': 12, 'gather': 16, 'noop': 2} bin_action_starts=36 | per-agent A0:22 A1:22
t=5400-7200 log_steps=44 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 8} bin_action_starts=30 | per-agent A0:22 A1:22
t=7200-9000 log_steps=34 {'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=30 | per-agent A0:17 A1:17
t=9000-10800 log_steps=37 {'noop': 4, 'process': 13, 'deposit': 12, 'gather': 8} bin_action_starts=25 | per-agent A0:18 A1:19
t=10800-12600 log_steps=40 {'process': 11, 'deposit': 12, 'gather': 15, 'noop': 2} bin_action_starts=32 | per-agent A0:20 A1:20
t=12600-14400 log_steps=36 {'gather': 9, 'noop': 4, 'process': 12, 'deposit': 11} bin_action_starts=27 | per-agent A0:15 A1:21
t=14400-16200 log_steps=40 {'process': 12, 'deposit': 13, 'gather': 13, 'noop': 2} bin_action_starts=32 | per-agent A0:22 A1:18
t=16200-18000 log_steps=41 {'gather': 11, 'noop': 4, 'process': 14, 'deposit': 12} bin_action_starts=30 | per-agent A0:20 A1:21
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 5000:1 7000:5 8000:1 9000:1 10000:1 14000:1 15000:1 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 7/120

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=20 A1 move_to critical=thermal(20%) energy=100
t=175 A0 gather critical=thermal(19%) energy=100
t=219 A1 gather critical=thermal(19%) energy=100
t=233 A0 gather critical=thermal(19%) energy=99
t=279 A1 gather critical=thermal(19%) energy=99
t=329 A0 gather critical=thermal(19%) energy=98
t=360 A1 gather critical=thermal(19%) energy=98
t=442 A0 gather critical=thermal(18%) energy=97
t=472 A1 gather critical=thermal(18%) energy=97
t=717 A0 noop critical=thermal(17%) energy=93
t=745 A1 noop critical=thermal(17%) energy=91
t=771 A0 process critical=thermal(17%) energy=100
t=802 A1 process critical=thermal(17%) energy=100
t=863 A0 deposit critical=thermal(17%) energy=100
t=899 A1 deposit critical=biofilter(18%) energy=100
t=918 A0 process critical=biofilter(18%) energy=100
t=926 A1 process critical=biofilter(18%) energy=100
t=958 A0 deposit critical=biofilter(18%) energy=100
t=968 A1 deposit critical=biofilter(18%) energy=100
t=974 A0 process critical=biofilter(18%) energy=100
t=1020 A1 process critical=biofilter(18%) energy=100
t=1064 A0 deposit critical=biofilter(18%) energy=100
t=1085 A1 deposit critical=biofilter(18%) energy=100
t=1145 A0 process critical=power(18%) energy=100
t=1186 A1 process critical=power(18%) energy=100
t=1209 A0 deposit critical=power(18%) energy=100
t=1289 A1 deposit critical=power(17%) energy=100
t=1449 A0 gather critical=power(16%) energy=100
t=1499 A0 gather critical=power(16%) energy=100
t=1540 A1 gather critical=power(16%) energy=100
t=1593 A0 gather critical=power(15%) energy=99
t=1594 A1 gather critical=power(15%) energy=100
t=1623 A0 gather critical=power(15%) energy=99
t=1673 A1 gather critical=power(15%) energy=99
t=1765 A1 gather critical=power(14%) energy=99
t=1924 A0 noop critical=power(13%) energy=90
t=1956 A0 process critical=power(13%) energy=95
t=2000 A0 deposit critical=power(13%) energy=100
t=2024 A0 process critical=power(16%) energy=100
t=2053 A1 noop critical=power(15%) energy=92
t=2057 A1 process critical=power(15%) energy=93
t=2072 A0 deposit critical=power(15%) energy=100
t=2103 A0 process critical=biofilter(16%) energy=100
t=2137 A1 deposit critical=biofilter(16%) energy=100
t=2180 A0 deposit critical=biofilter(16%) energy=100
t=2200 A1 process critical=biofilter(16%) energy=100
t=2244 A0 process critical=biofilter(16%) energy=100
t=2275 A1 deposit critical=biofilter(16%) energy=100
t=2285 A0 deposit critical=biofilter(16%) energy=100
t=2301 A1 process critical=biofilter(16%) energy=100
t=2353 A1 deposit critical=biofilter(16%) energy=100
t=2374 A1 process critical=biofilter(16%) energy=100
t=2413 A1 deposit critical=biofilter(16%) energy=100
t=2602 A0 gather critical=biofilter(16%) energy=100
t=2656 A0 gather critical=biofilter(15%) energy=99
t=2699 A1 gather critical=biofilter(15%) energy=100
t=2741 A0 gather critical=biofilter(15%) energy=99
t=2793 A1 gather critical=biofilter(15%) energy=99
t=2829 A0 gather critical=biofilter(15%) energy=98
t=2861 A1 gather critical=biofilter(15%) energy=99
t=2946 A1 gather critical=biofilter(15%) energy=98
t=3261 A0 noop critical=biofilter(14%) energy=91
t=3314 A0 process critical=biofilter(14%) energy=99
t=3371 A1 noop critical=biofilter(14%) energy=93
t=3398 A0 deposit critical=biofilter(14%) energy=100
t=3434 A1 process critical=biofilter(16%) energy=100
t=3492 A0 process critical=biofilter(16%) energy=100
t=3509 A1 deposit critical=biofilter(16%) energy=100
t=3548 A1 process critical=biofilter(18%) energy=100
t=3600 A0 deposit critical=biofilter(18%) energy=100
t=3623 A1 deposit critical=biofilter(20%) energy=100
t=3656 A0 process critical=thermal(20%) energy=100
t=3657 A1 process critical=thermal(20%) energy=100
t=3708 A0 deposit critical=thermal(20%) energy=100
t=3720 A1 deposit critical=thermal(20%) energy=100
t=3770 A0 process critical=thermal(20%) energy=100
t=3804 A1 process critical=thermal(20%) energy=100
t=3809 A0 deposit critical=thermal(20%) energy=100
t=3847 A1 deposit critical=thermal(20%) energy=100
t=3992 A0 gather critical=thermal(19%) energy=100
t=4015 A0 gather critical=thermal(19%) energy=99
t=4043 A0 gather critical=thermal(19%) energy=98
t=4076 A1 gather critical=thermal(19%) energy=100
t=4126 A0 gather critical=thermal(19%) energy=97
t=4166 A1 gather critical=thermal(18%) energy=99
t=4236 A1 gather critical=thermal(18%) energy=98
t=4260 A1 gather critical=thermal(18%) energy=97
t=4422 A0 noop critical=thermal(17%) energy=93
t=4435 A0 process critical=thermal(17%) energy=95
t=4469 A0 deposit critical=thermal(17%) energy=100
t=4473 A0 process critical=thermal(19%) energy=100
t=4502 A1 noop critical=thermal(19%) energy=91
t=4515 A1 process critical=thermal(19%) energy=93
t=4540 A0 deposit critical=thermal(19%) energy=100
t=4592 A0 process critical=thermal(20%) energy=100
t=4631 A1 deposit critical=thermal(20%) energy=100
t=4672 A0 deposit critical=power(20%) energy=100
t=4697 A1 process critical=power(20%) energy=100
t=4708 A0 process critical=power(20%) energy=100
t=4751 A1 deposit critical=power(20%) energy=100
t=4796 A0 deposit critical=power(20%) energy=100
t=4819 A1 process critical=power(19%) energy=100
t=4871 A1 deposit critical=power(19%) energy=100
t=4896 A1 process critical=power(19%) energy=100
t=4936 A1 deposit critical=power(19%) energy=100
t=5065 A0 gather critical=power(18%) energy=100
t=5086 A0 gather critical=power(18%) energy=100
t=5125 A0 gather critical=power(17%) energy=99
t=5170 A0 gather critical=power(17%) energy=99
t=5174 A1 gather critical=power(17%) energy=100
t=5231 A1 gather critical=power(17%) energy=100
t=5262 A1 gather critical=power(17%) energy=99
t=5301 A1 gather critical=power(16%) energy=99
t=5462 A0 noop critical=power(15%) energy=94
t=5498 A0 process critical=power(15%) energy=100
t=5532 A0 deposit critical=power(15%) energy=100
t=5578 A1 noop critical=power(18%) energy=93
t=5600 A0 process critical=power(18%) energy=100
t=5645 A1 process critical=power(17%) energy=100
t=5660 A0 deposit critical=power(17%) energy=100
t=5704 A0 process critical=power(20%) energy=100
t=5750 A1 deposit critical=power(20%) energy=100
t=5782 A0 deposit critical=thermal(21%) energy=100
t=5811 A1 process critical=thermal(21%) energy=100
t=5846 A0 process critical=thermal(21%) energy=100
t=5863 A1 deposit critical=thermal(21%) energy=100
t=5881 A1 process critical=thermal(21%) energy=100
t=5912 A0 deposit critical=thermal(21%) energy=100
t=5948 A1 deposit critical=thermal(21%) energy=100
t=5988 A1 process critical=thermal(21%) energy=100
t=6022 A1 deposit critical=thermal(20%) energy=100
t=6137 A0 gather critical=thermal(20%) energy=100
t=6186 A0 gather critical=thermal(20%) energy=99
t=6232 A1 gather critical=thermal(20%) energy=100
t=6260 A0 gather critical=thermal(20%) energy=98
t=6313 A1 gather critical=thermal(19%) energy=99
t=6340 A0 gather critical=thermal(19%) energy=97
t=6358 A1 gather critical=thermal(19%) energy=98
t=6403 A1 gather critical=thermal(19%) energy=97
t=6614 A0 noop critical=thermal(18%) energy=97
t=6660 A0 process critical=thermal(18%) energy=100
t=6680 A1 noop critical=thermal(18%) energy=93
t=6717 A1 process critical=thermal(18%) energy=99
t=6757 A0 deposit critical=thermal(18%) energy=100
t=6796 A1 deposit critical=thermal(19%) energy=100
t=6849 A0 process critical=thermal(19%) energy=100
t=6891 A1 process critical=thermal(19%) energy=100
t=6916 A0 deposit critical=thermal(19%) energy=100
t=6952 A0 process critical=thermal(20%) energy=100
t=6954 A1 deposit critical=thermal(20%) energy=100
t=6973 A1 process critical=thermal(21%) energy=100
t=7011 A0 deposit critical=thermal(21%) energy=100
t=7040 A1 deposit critical=thermal(22%) energy=100
t=7056 A0 process critical=thermal(23%) energy=100
t=7073 A1 process critical=thermal(22%) energy=100
t=7090 A0 deposit critical=thermal(22%) energy=100
t=7142 A1 deposit critical=thermal(23%) energy=100
t=7310 A0 gather critical=biofilter(23%) energy=100
t=7339 A0 gather critical=biofilter(23%) energy=99
t=7372 A0 gather critical=biofilter(23%) energy=98
t=7416 A0 gather critical=thermal(23%) energy=97
t=7472 A1 gather critical=thermal(23%) energy=100
t=7551 A1 gather critical=thermal(23%) energy=99
t=7598 A1 gather critical=thermal(23%) energy=99
t=7646 A1 gather critical=thermal(22%) energy=98
t=7706 A0 noop critical=thermal(22%) energy=91
t=7729 A0 process critical=thermal(22%) energy=94
t=7820 A0 deposit critical=thermal(22%) energy=100
t=7868 A0 process critical=biofilter(22%) energy=100
t=7915 A0 deposit critical=thermal(22%) energy=100
t=7960 A0 process critical=biofilter(22%) energy=100
t=8014 A0 deposit critical=biofilter(22%) energy=100
t=8025 A1 noop critical=biofilter(22%) energy=90
t=8057 A0 process critical=biofilter(22%) energy=100
t=8084 A1 process critical=biofilter(22%) energy=99
t=8135 A0 deposit critical=biofilter(22%) energy=100
t=8171 A1 deposit critical=biofilter(22%) energy=100
t=8251 A1 process critical=biofilter(22%) energy=100
t=8282 A1 deposit critical=biofilter(22%) energy=100
t=8343 A1 process critical=biofilter(22%) energy=100
t=8386 A1 deposit critical=power(21%) energy=100
t=8392 A1 process critical=power(21%) energy=100
t=8448 A1 deposit critical=power(21%) energy=100
t=8513 A0 gather critical=power(21%) energy=100
t=8597 A0 gather critical=power(20%) energy=99
t=8615 A0 gather critical=power(20%) energy=99
t=8668 A1 gather critical=power(20%) energy=100
t=8703 A0 gather critical=power(19%) energy=98
t=8724 A1 gather critical=power(19%) energy=100
t=8796 A1 gather critical=power(19%) energy=99
t=8823 A1 gather critical=power(19%) energy=99
t=9085 A1 noop critical=power(17%) energy=93
t=9106 A1 process critical=power(17%) energy=96
t=9140 A0 noop critical=power(17%) energy=92
t=9168 A1 deposit critical=power(17%) energy=100
t=9216 A0 process critical=power(19%) energy=100
t=9234 A1 process critical=power(19%) energy=100
t=9266 A0 deposit critical=power(19%) energy=100
t=9296 A1 deposit critical=power(19%) energy=100
t=9320 A0 process critical=biofilter(20%) energy=100
t=9376 A1 process critical=biofilter(20%) energy=100
t=9414 A0 deposit critical=biofilter(20%) energy=100
t=9415 A1 deposit critical=biofilter(20%) energy=100
t=9454 A0 process critical=biofilter(20%) energy=100
t=9470 A1 process critical=biofilter(20%) energy=100
t=9488 A0 deposit critical=biofilter(20%) energy=100
t=9513 A0 process critical=biofilter(20%) energy=100
t=9542 A1 deposit critical=biofilter(20%) energy=100
t=9583 A0 deposit critical=biofilter(19%) energy=100
t=9835 A1 gather critical=biofilter(19%) energy=100
t=9862 A1 gather critical=biofilter(19%) energy=99
t=9897 A0 gather critical=biofilter(19%) energy=100
t=9932 A1 gather critical=biofilter(19%) energy=99
t=9947 A0 gather critical=biofilter(19%) energy=99
t=9982 A1 gather critical=biofilter(19%) energy=98
t=10028 A0 gather critical=biofilter(19%) energy=99
t=10094 A0 gather critical=biofilter(19%) energy=98
t=10422 A1 noop critical=biofilter(18%) energy=92
t=10448 A1 process critical=biofilter(18%) energy=96
t=10496 A0 noop critical=biofilter(18%) energy=92
t=10557 A1 deposit critical=biofilter(18%) energy=100
t=10618 A0 process critical=biofilter(20%) energy=100
t=10654 A1 process critical=power(19%) energy=100
t=10679 A0 deposit critical=power(19%) energy=100
t=10717 A0 process critical=power(19%) energy=100
t=10727 A1 deposit critical=power(19%) energy=100
t=10782 A1 process critical=power(19%) energy=100
t=10787 A0 deposit critical=power(19%) energy=100
t=10828 A0 process critical=power(18%) energy=100
t=10833 A1 deposit critical=power(18%) energy=100
t=10850 A1 process critical=power(18%) energy=100
t=10887 A0 deposit critical=power(18%) energy=100
t=10898 A1 deposit critical=power(18%) energy=100
t=10921 A0 process critical=power(18%) energy=100
t=10977 A0 deposit critical=power(17%) energy=100
t=11133 A1 gather critical=power(17%) energy=100
t=11164 A1 gather critical=power(16%) energy=100
t=11185 A0 gather critical=power(16%) energy=100
t=11218 A1 gather critical=power(16%) energy=99
t=11236 A0 gather critical=power(16%) energy=100
t=11274 A1 gather critical=power(16%) energy=99
t=11311 A0 gather critical=power(15%) energy=99
t=11372 A0 gather critical=power(15%) energy=99
t=11552 A1 noop critical=power(14%) energy=90
t=11592 A1 process critical=power(14%) energy=96
t=11640 A0 noop critical=power(13%) energy=91
t=11707 A1 deposit critical=power(13%) energy=100
t=11732 A0 process critical=power(16%) energy=100
t=11769 A1 process critical=power(16%) energy=100
t=11815 A0 deposit critical=power(15%) energy=100
t=11852 A1 deposit critical=power(18%) energy=100
t=11893 A0 process critical=power(21%) energy=100
t=11941 A1 process critical=power(21%) energy=100
t=11950 A0 deposit critical=power(21%) energy=100
t=11978 A0 process critical=power(21%) energy=100
t=11996 A1 deposit critical=power(21%) energy=100
t=12035 A1 process critical=power(22%) energy=100
t=12049 A0 deposit critical=power(22%) energy=100
t=12084 A0 process critical=power(23%) energy=100
t=12124 A1 deposit critical=power(22%) energy=100
t=12161 A0 deposit critical=power(23%) energy=100
t=12426 A1 gather critical=power(23%) energy=100
t=12458 A0 gather critical=power(22%) energy=100
t=12488 A1 gather critical=power(22%) energy=100
t=12489 A0 gather critical=power(22%) energy=100
t=12535 A1 gather critical=power(22%) energy=99
t=12564 A0 gather critical=power(22%) energy=99
t=12582 A1 gather critical=power(22%) energy=99
t=12625 A0 gather critical=power(21%) energy=99
t=12877 A1 noop critical=power(20%) energy=92
t=12881 A1 process critical=power(20%) energy=93
t=12916 A1 deposit critical=power(20%) energy=98
t=12965 A0 noop critical=power(21%) energy=96
t=13003 A1 process critical=power(21%) energy=100
t=13072 A0 process critical=power(21%) energy=100
t=13120 A1 deposit critical=power(20%) energy=100
t=13151 A0 deposit critical=power(21%) energy=100
t=13175 A1 process critical=power(22%) energy=100
t=13217 A0 process critical=power(22%) energy=100
t=13253 A1 deposit critical=power(22%) energy=100
t=13289 A0 deposit critical=power(22%) energy=100
t=13353 A1 process critical=power(23%) energy=100
t=13407 A0 process critical=power(23%) energy=100
t=13435 A1 deposit critical=power(22%) energy=100
t=13492 A0 deposit critical=power(23%) energy=100
t=13523 A0 process critical=power(24%) energy=100
t=13560 A0 deposit critical=power(24%) energy=100
t=13655 A1 gather critical=power(24%) energy=100
t=13706 A1 gather critical=power(24%) energy=100
t=13752 A1 gather critical=power(23%) energy=99
t=13817 A1 gather critical=power(23%) energy=99
t=13852 A0 gather critical=power(23%) energy=100
t=13927 A0 gather critical=power(22%) energy=100
t=13990 A0 gather critical=power(22%) energy=99
t=14053 A0 gather critical=power(22%) energy=99
t=14158 A1 noop critical=power(21%) energy=94
t=14182 A1 process critical=power(21%) energy=98
t=14225 A1 deposit critical=power(21%) energy=100
t=14232 A1 process critical=power(22%) energy=100
t=14282 A1 deposit critical=power(22%) energy=100
t=14283 A1 process critical=power(23%) energy=100
t=14334 A1 deposit critical=power(23%) energy=100
t=14375 A0 noop critical=power(24%) energy=94
t=14386 A1 process critical=power(24%) energy=100
t=14400 A0 process critical=power(23%) energy=97
t=14437 A1 deposit critical=power(23%) energy=100
t=14454 A0 deposit critical=power(24%) energy=100
t=14529 A0 process critical=thermal(25%) energy=100
t=14586 A0 deposit critical=thermal(24%) energy=100
t=14640 A0 process critical=thermal(24%) energy=100
t=14680 A1 gather critical=thermal(24%) energy=100
t=14712 A0 deposit critical=thermal(24%) energy=100
t=14735 A1 gather critical=thermal(24%) energy=99
t=14756 A0 process critical=thermal(24%) energy=100
t=14796 A1 gather critical=thermal(24%) energy=98
t=14867 A0 deposit critical=thermal(23%) energy=100
t=14884 A1 gather critical=thermal(23%) energy=97
t=15085 A0 gather critical=thermal(22%) energy=100
t=15105 A0 gather critical=thermal(22%) energy=99
t=15152 A1 noop critical=thermal(22%) energy=95
t=15157 A0 gather critical=thermal(22%) energy=98
t=15190 A1 process critical=thermal(22%) energy=100
t=15221 A0 gather critical=thermal(22%) energy=97
t=15243 A1 deposit critical=thermal(22%) energy=100
t=15336 A1 process critical=power(23%) energy=100
t=15382 A1 deposit critical=power(22%) energy=100
t=15393 A1 process critical=power(22%) energy=100
t=15430 A1 deposit critical=power(22%) energy=100
t=15495 A1 process critical=power(22%) energy=100
t=15496 A0 noop critical=power(22%) energy=93
t=15526 A0 process critical=power(22%) energy=97
t=15586 A1 deposit critical=power(21%) energy=100
t=15613 A0 deposit critical=power(21%) energy=100
t=15670 A0 process critical=power(21%) energy=100
t=15701 A0 deposit critical=power(20%) energy=100
t=15757 A0 process critical=power(20%) energy=100
t=15788 A0 deposit critical=power(20%) energy=100
t=15799 A0 process critical=power(20%) energy=100
t=15883 A1 gather critical=power(19%) energy=100
t=15916 A0 deposit critical=power(19%) energy=100
t=15948 A1 gather critical=power(19%) energy=100
t=15996 A1 gather critical=power(19%) energy=99
t=16034 A1 gather critical=power(18%) energy=99
t=16176 A0 gather critical=power(18%) energy=100
t=16213 A0 gather critical=power(17%) energy=100
t=16232 A0 gather critical=power(17%) energy=99
t=16251 A0 gather critical=power(17%) energy=99
t=16334 A1 noop critical=power(17%) energy=91
t=16369 A1 process critical=power(16%) energy=96
t=16414 A1 deposit critical=power(16%) energy=100
t=16430 A1 process critical=power(19%) energy=100
t=16468 A1 deposit critical=power(19%) energy=100
t=16508 A1 process critical=power(19%) energy=100
t=16520 A0 noop critical=power(19%) energy=92
t=16548 A0 process critical=power(19%) energy=96
t=16576 A1 deposit critical=power(19%) energy=100
t=16634 A1 process critical=power(20%) energy=100
t=16662 A0 deposit critical=power(20%) energy=100
t=16696 A0 process critical=power(20%) energy=100
t=16717 A1 deposit critical=power(20%) energy=100
t=16793 A0 deposit critical=power(21%) energy=100
t=16835 A0 process critical=power(21%) energy=100
t=16866 A0 deposit critical=power(21%) energy=100
t=16906 A0 process critical=power(22%) energy=100
t=16961 A1 gather critical=power(22%) energy=100
t=16980 A0 deposit critical=power(22%) energy=100
t=17023 A1 gather critical=power(22%) energy=100
t=17087 A1 gather critical=power(22%) energy=99
t=17115 A1 gather critical=power(22%) energy=99
t=17268 A0 gather critical=power(21%) energy=100
t=17310 A0 gather critical=power(21%) energy=100
t=17372 A1 noop critical=power(20%) energy=91
t=17417 A0 gather critical=power(20%) energy=99
t=17486 A1 process critical=power(19%) energy=100
t=17539 A0 gather critical=power(19%) energy=99
t=17575 A1 deposit critical=power(19%) energy=100
t=17700 A1 process critical=power(20%) energy=100
t=17751 A1 deposit critical=power(20%) energy=100
t=17796 A1 process critical=power(21%) energy=100
t=17870 A0 noop critical=power(20%) energy=94
t=17911 A1 deposit critical=power(20%) energy=100
t=17922 A0 process critical=power(21%) energy=100
t=17956 A1 process critical=power(21%) energy=100
t=17969 A0 deposit critical=power(21%) energy=100
t=17975 A0 process critical=biofilter(21%) energy=100
