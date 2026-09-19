## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k32/s30_a1 controller=heuristic condition=heuristic_L1_k32 config=level1_1x arm=k32 K=32 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=40.74 cv=0.79 dispatches=442 log_steps=384 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=6748 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=9 B=17 (OBS t=2000) I=100.0
t=3600 20% T=21 P=21 B=16 (OBS t=3509) I=100.0
t=5400 30% T=13 P=29 B=26 (OBS t=5510) I=100.0
t=7200 40% T=20 P=17 B=24 (OBS t=7011) I=100.0
t=9000 50% T=17 P=17 B=20 (OBS t=9013) I=100.0
t=10800 60% T=19 P=12 B=17 (OBS t=11026) I=100.0
t=12600 70% T=13 P=9 B=14 (OBS t=12535) I=100.0
t=14400 80% T=9 P=7 B=11 (OBS t=14506) I=100.0
t=16200 90% T=5 P=4 B=8 (OBS t=16034) I=100.0
t=18000 100% T=3 P=0 B=5 (OBS t=18015) I=34.9
t=1 thermal first <= 25% (controller critical= readout)
t=899 power first <= 25% (controller critical= readout)
t=1924 power first <= 10% (controller critical= readout)
t=2180 biofilter first <= 25% (controller critical= readout)
t=13655 thermal first <= 10% (controller critical= readout)
t=16468 power first <= 0% (controller critical= readout)
t=17230 thermal first <= 0% (controller critical= readout)
t=17334 integrity first < 100 (99.90)
t=18000 integrity floor 34.91
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1271 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 414t in 5 spans
t=1271-2352 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 288t in 5 spans
t=2352-3835 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 419t in 4 spans
t=3835-4956 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 343t in 4 spans
t=4956-6008 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 370t in 5 spans
t=6008-7197 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 443t in 5 spans
t=7197-8635 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 580t in 5 spans
t=8635-9758 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 384t in 4 spans
t=9758-10942 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 380t in 5 spans
t=10942-12235 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 543t in 5 spans
t=12235-13475 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 454t in 4 spans
t=13475-14549 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 207t in 3 spans
t=14549-15690 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 393t in 4 spans
t=15690-16926 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 356t in 4 spans
t=16926-18000 A0.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x3 | deposit x2 | idle 268t in 3 spans
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'T': 20, 'P': 36, 'B/T': 4} mean_cycle=1199t idle=5842t (32.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 60, 'noop': 15, 'process': 59, 'deposit': 58}
t=40-1330 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 445t in 5 spans
t=1330-2443 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 227t in 3 spans
t=2443-3914 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 403t in 5 spans
t=3914-5106 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 374t in 5 spans
t=5106-6157 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 244t in 4 spans
t=6157-7259 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 402t in 5 spans
t=7259-8688 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 588t in 5 spans
t=8688-9775 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 369t in 5 spans
t=9775-11013 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 377t in 5 spans
t=11013-12280 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 500t in 5 spans
t=12280-13609 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 504t in 5 spans
t=13609-14732 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 298t in 4 spans
t=14732-15808 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 360t in 4 spans
t=15808-17062 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 414t in 5 spans
t=17062-18000 A1.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x2 | deposit x1 | idle 151t in 2 spans
t=0-18000 A1 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'T': 24, 'P': 32, 'B/T': 4} mean_cycle=1197t idle=5656t (31.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 60, 'noop': 15, 'process': 58, 'deposit': 57}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=16468 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 move
t=17230 E.3 thermal at 0% (offline) per controller critical= readout | agents: A0 route>Z0 move, A1 Z2 move
t=17334-17617 E.4 integrity 100.0->71.4 (declining)
t=17636-18000 E.5 integrity 71.4->34.9 (declining, until end)
t=18000 E.6 end of metrics log outcome=win
t=17539-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17539 A0 noop critical=thermal(0%) energy=92
t=17575 A0 process critical=thermal(0%) energy=93
t=17617 A0 deposit critical=thermal(0%) energy=94
t=17700 A1 noop critical=power(0%) energy=99
t=17751 A0 process critical=power(0%) energy=100
t=17796 A1 process critical=power(0%) energy=100
t=17911 A0 deposit critical=power(0%) energy=100
t=17922 A1 deposit critical=power(0%) energy=100
t=17956 A0 process critical=power(0%) energy=100
t=17969 A1 process critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=31 | per-agent A0:18 A1:18
t=1800-3600 log_steps=34 {'noop': 4, 'process': 12, 'deposit': 10, 'gather': 8} bin_action_starts=25 | per-agent A0:17 A1:17
t=3600-5400 log_steps=42 {'deposit': 14, 'process': 12, 'gather': 14, 'noop': 2} bin_action_starts=33 | per-agent A0:22 A1:20
t=5400-7200 log_steps=45 {'gather': 10, 'noop': 4, 'process': 16, 'deposit': 15} bin_action_starts=32 | per-agent A0:22 A1:23
t=7200-9000 log_steps=34 {'deposit': 9, 'gather': 15, 'noop': 2, 'process': 8} bin_action_starts=28 | per-agent A0:17 A1:17
t=9000-10800 log_steps=38 {'gather': 9, 'noop': 4, 'process': 13, 'deposit': 12} bin_action_starts=28 | per-agent A0:19 A1:19
t=10800-12600 log_steps=40 {'process': 11, 'deposit': 12, 'gather': 15, 'noop': 2} bin_action_starts=32 | per-agent A0:20 A1:20
t=12600-14400 log_steps=38 {'gather': 9, 'noop': 4, 'process': 13, 'deposit': 12} bin_action_starts=28 | per-agent A0:20 A1:18
t=14400-16200 log_steps=39 {'process': 11, 'deposit': 12, 'gather': 14, 'noop': 2} bin_action_starts=32 | per-agent A0:19 A1:20
t=16200-18000 log_steps=38 {'gather': 10, 'noop': 4, 'process': 13, 'deposit': 11} bin_action_starts=28 | per-agent A0:19 A1:19
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 4000:1 6000:1 8000:4 13000:2 14000:2 16000:1 17000:1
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
t=899 A1 deposit critical=power(18%) energy=100
t=918 A0 process critical=power(18%) energy=100
t=926 A1 process critical=power(18%) energy=100
t=958 A0 deposit critical=power(17%) energy=100
t=968 A1 deposit critical=power(17%) energy=100
t=974 A0 process critical=power(17%) energy=100
t=1020 A1 process critical=power(17%) energy=100
t=1064 A0 deposit critical=power(16%) energy=100
t=1085 A1 deposit critical=power(16%) energy=100
t=1145 A0 process critical=power(16%) energy=100
t=1186 A1 process critical=power(16%) energy=100
t=1209 A0 deposit critical=power(15%) energy=100
t=1289 A1 deposit critical=power(15%) energy=100
t=1449 A0 gather critical=power(13%) energy=100
t=1499 A0 gather critical=power(13%) energy=100
t=1540 A1 gather critical=power(13%) energy=100
t=1593 A0 gather critical=power(12%) energy=99
t=1594 A1 gather critical=power(12%) energy=100
t=1623 A0 gather critical=power(12%) energy=99
t=1673 A1 gather critical=power(12%) energy=99
t=1765 A1 gather critical=power(11%) energy=99
t=1924 A0 noop critical=power(10%) energy=90
t=1956 A0 process critical=power(9%) energy=95
t=2000 A0 deposit critical=power(9%) energy=100
t=2024 A0 process critical=power(12%) energy=100
t=2053 A1 noop critical=power(12%) energy=92
t=2057 A1 process critical=power(12%) energy=93
t=2072 A0 deposit critical=power(11%) energy=100
t=2103 A0 process critical=power(14%) energy=100
t=2137 A1 deposit critical=power(14%) energy=100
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
t=3656 A0 process critical=power(20%) energy=100
t=3657 A1 process critical=power(20%) energy=100
t=3708 A0 deposit critical=power(19%) energy=100
t=3720 A1 deposit critical=power(19%) energy=100
t=3770 A0 process critical=power(19%) energy=100
t=3804 A1 process critical=power(19%) energy=100
t=3809 A0 deposit critical=power(19%) energy=100
t=3847 A1 deposit critical=power(18%) energy=100
t=4015 A0 gather critical=power(17%) energy=100
t=4043 A0 gather critical=power(17%) energy=100
t=4076 A0 gather critical=power(16%) energy=99
t=4126 A1 gather critical=power(16%) energy=100
t=4166 A0 gather critical=power(16%) energy=99
t=4205 A1 gather critical=power(15%) energy=100
t=4260 A1 gather critical=power(15%) energy=99
t=4299 A1 gather critical=power(15%) energy=99
t=4469 A0 noop critical=power(13%) energy=91
t=4473 A0 process critical=power(13%) energy=92
t=4515 A0 deposit critical=power(13%) energy=98
t=4540 A0 process critical=power(16%) energy=100
t=4592 A1 noop critical=power(15%) energy=94
t=4631 A0 deposit critical=power(15%) energy=100
t=4672 A1 process critical=thermal(16%) energy=100
t=4697 A0 process critical=thermal(16%) energy=100
t=4708 A1 deposit critical=thermal(16%) energy=100
t=4751 A1 process critical=thermal(16%) energy=100
t=4796 A0 deposit critical=thermal(16%) energy=100
t=4819 A1 deposit critical=thermal(16%) energy=100
t=4844 A0 process critical=thermal(16%) energy=100
t=4871 A1 process critical=thermal(16%) energy=100
t=4896 A0 deposit critical=thermal(16%) energy=100
t=4982 A1 deposit critical=thermal(15%) energy=100
t=5008 A1 process critical=thermal(15%) energy=100
t=5065 A1 deposit critical=thermal(15%) energy=100
t=5125 A0 gather critical=thermal(15%) energy=100
t=5170 A0 gather critical=thermal(15%) energy=99
t=5207 A0 gather critical=thermal(14%) energy=98
t=5231 A0 gather critical=thermal(14%) energy=97
t=5262 A1 gather critical=thermal(14%) energy=100
t=5332 A1 gather critical=thermal(14%) energy=99
t=5409 A1 gather critical=thermal(14%) energy=98
t=5462 A1 gather critical=thermal(14%) energy=97
t=5498 A0 noop critical=thermal(13%) energy=91
t=5578 A0 process critical=thermal(13%) energy=100
t=5645 A0 deposit critical=thermal(13%) energy=100
t=5660 A0 process critical=thermal(15%) energy=100
t=5704 A0 deposit critical=thermal(15%) energy=100
t=5750 A1 noop critical=thermal(15%) energy=94
t=5782 A0 process critical=thermal(15%) energy=100
t=5811 A1 process critical=thermal(15%) energy=100
t=5846 A0 deposit critical=thermal(15%) energy=100
t=5863 A1 deposit critical=thermal(16%) energy=100
t=5881 A0 process critical=thermal(17%) energy=100
t=5912 A1 process critical=thermal(17%) energy=100
t=5948 A0 deposit critical=thermal(17%) energy=100
t=5962 A1 deposit critical=thermal(18%) energy=100
t=6022 A1 process critical=thermal(18%) energy=100
t=6053 A1 deposit critical=thermal(18%) energy=100
t=6075 A1 process critical=thermal(19%) energy=100
t=6106 A1 deposit critical=thermal(19%) energy=100
t=6186 A0 gather critical=thermal(20%) energy=100
t=6232 A0 gather critical=thermal(20%) energy=99
t=6260 A0 gather critical=thermal(20%) energy=98
t=6313 A1 gather critical=thermal(19%) energy=100
t=6340 A0 gather critical=thermal(19%) energy=97
t=6358 A1 gather critical=thermal(19%) energy=99
t=6403 A1 gather critical=thermal(19%) energy=98
t=6465 A1 gather critical=thermal(19%) energy=97
t=6614 A0 noop critical=thermal(18%) energy=97
t=6660 A0 process critical=thermal(18%) energy=100
t=6717 A1 noop critical=thermal(18%) energy=93
t=6757 A0 deposit critical=thermal(18%) energy=100
t=6796 A1 process critical=thermal(19%) energy=100
t=6849 A0 process critical=power(18%) energy=100
t=6891 A1 deposit critical=power(18%) energy=100
t=6916 A0 deposit critical=power(18%) energy=100
t=6952 A1 process critical=power(17%) energy=100
t=6954 A0 process critical=power(17%) energy=100
t=7011 A1 deposit critical=power(17%) energy=100
t=7040 A0 deposit critical=power(17%) energy=100
t=7056 A1 process critical=power(17%) energy=100
t=7073 A0 process critical=power(16%) energy=100
t=7090 A1 deposit critical=power(16%) energy=100
t=7124 A1 process critical=power(16%) energy=100
t=7142 A0 deposit critical=power(16%) energy=100
t=7201 A1 deposit critical=power(15%) energy=100
t=7372 A0 gather critical=power(14%) energy=100
t=7416 A0 gather critical=power(14%) energy=100
t=7472 A1 gather critical=power(13%) energy=100
t=7507 A0 gather critical=power(13%) energy=99
t=7551 A1 gather critical=power(13%) energy=100
t=7598 A0 gather critical=power(12%) energy=99
t=7646 A1 gather critical=power(12%) energy=99
t=7672 A1 gather critical=power(12%) energy=99
t=7915 A0 noop critical=power(10%) energy=95
t=7960 A1 noop critical=power(9%) energy=96
t=8014 A0 process critical=power(9%) energy=100
t=8025 A1 process critical=power(9%) energy=100
t=8057 A0 deposit critical=power(9%) energy=100
t=8084 A1 deposit critical=power(11%) energy=100
t=8135 A0 process critical=power(14%) energy=100
t=8171 A1 process critical=power(14%) energy=100
t=8212 A0 deposit critical=power(13%) energy=100
t=8251 A1 deposit critical=power(16%) energy=100
t=8282 A0 process critical=power(17%) energy=100
t=8343 A1 process critical=power(16%) energy=100
t=8386 A0 deposit critical=power(16%) energy=100
t=8392 A1 deposit critical=power(19%) energy=100
t=8448 A0 process critical=thermal(19%) energy=100
t=8458 A1 process critical=thermal(19%) energy=100
t=8513 A0 deposit critical=power(19%) energy=100
t=8597 A1 deposit critical=thermal(19%) energy=100
t=8796 A0 gather critical=thermal(18%) energy=100
t=8823 A0 gather critical=thermal(18%) energy=99
t=8841 A1 gather critical=thermal(18%) energy=100
t=8872 A0 gather critical=thermal(18%) energy=98
t=8893 A1 gather critical=thermal(18%) energy=99
t=8913 A0 gather critical=thermal(18%) energy=97
t=8967 A1 gather critical=power(17%) energy=98
t=9030 A1 gather critical=power(17%) energy=97
t=9216 A0 noop critical=power(15%) energy=91
t=9234 A0 process critical=power(15%) energy=94
t=9266 A1 noop critical=power(15%) energy=92
t=9296 A0 deposit critical=power(15%) energy=100
t=9320 A1 process critical=power(14%) energy=100
t=9376 A0 process critical=power(14%) energy=100
t=9414 A1 deposit critical=power(14%) energy=100
t=9415 A0 deposit critical=power(14%) energy=100
t=9454 A1 process critical=power(13%) energy=100
t=9470 A0 process critical=power(13%) energy=100
t=9488 A1 deposit critical=power(13%) energy=100
t=9513 A1 process critical=power(13%) energy=100
t=9542 A0 deposit critical=power(13%) energy=100
t=9563 A0 process critical=power(13%) energy=100
t=9583 A1 deposit critical=power(12%) energy=100
t=9621 A1 process critical=power(12%) energy=100
t=9661 A0 deposit critical=power(12%) energy=100
t=9706 A1 deposit critical=power(11%) energy=100
t=9932 A0 gather critical=power(10%) energy=100
t=9947 A1 gather critical=power(9%) energy=100
t=9982 A0 gather critical=power(9%) energy=100
t=10028 A1 gather critical=power(9%) energy=100
t=10062 A0 gather critical=power(9%) energy=99
t=10094 A1 gather critical=power(8%) energy=99
t=10136 A0 gather critical=power(8%) energy=99
t=10162 A1 gather critical=power(8%) energy=99
t=10422 A0 noop critical=power(6%) energy=90
t=10448 A0 process critical=power(5%) energy=94
t=10496 A1 noop critical=power(5%) energy=95
t=10557 A0 deposit critical=power(5%) energy=100
t=10618 A1 process critical=power(7%) energy=100
t=10654 A0 process critical=power(7%) energy=100
t=10679 A1 deposit critical=power(7%) energy=100
t=10717 A1 process critical=power(8%) energy=100
t=10727 A0 deposit critical=power(8%) energy=100
t=10782 A0 process critical=power(9%) energy=100
t=10787 A1 deposit critical=power(9%) energy=100
t=10828 A1 process critical=power(9%) energy=100
t=10833 A0 deposit critical=power(9%) energy=100
t=10850 A0 process critical=power(10%) energy=100
t=10887 A1 deposit critical=power(10%) energy=100
t=10898 A0 deposit critical=power(11%) energy=100
t=10921 A1 process critical=power(12%) energy=100
t=10977 A1 deposit critical=power(11%) energy=100
t=11133 A0 gather critical=power(11%) energy=100
t=11164 A0 gather critical=power(11%) energy=100
t=11185 A1 gather critical=power(11%) energy=100
t=11218 A0 gather critical=power(10%) energy=99
t=11236 A1 gather critical=power(10%) energy=100
t=11274 A0 gather critical=power(10%) energy=99
t=11311 A1 gather critical=power(10%) energy=99
t=11372 A1 gather critical=power(9%) energy=99
t=11552 A0 noop critical=power(8%) energy=90
t=11592 A0 process critical=power(7%) energy=96
t=11640 A1 noop critical=power(7%) energy=91
t=11707 A0 deposit critical=power(6%) energy=100
t=11732 A1 process critical=power(8%) energy=100
t=11769 A0 process critical=power(8%) energy=100
t=11815 A1 deposit critical=power(8%) energy=100
t=11852 A0 deposit critical=power(8%) energy=100
t=11893 A1 process critical=power(9%) energy=100
t=11941 A0 process critical=power(9%) energy=100
t=11950 A1 deposit critical=power(8%) energy=100
t=11978 A1 process critical=power(9%) energy=100
t=11996 A0 deposit critical=power(9%) energy=100
t=12035 A0 process critical=power(10%) energy=100
t=12049 A1 deposit critical=power(10%) energy=100
t=12084 A1 process critical=power(10%) energy=100
t=12124 A0 deposit critical=power(10%) energy=100
t=12161 A1 deposit critical=power(11%) energy=100
t=12426 A0 gather critical=power(10%) energy=100
t=12458 A1 gather critical=power(9%) energy=100
t=12488 A0 gather critical=power(9%) energy=100
t=12489 A1 gather critical=power(9%) energy=100
t=12535 A0 gather critical=power(9%) energy=99
t=12564 A1 gather critical=power(9%) energy=99
t=12582 A0 gather critical=power(8%) energy=99
t=12625 A1 gather critical=power(8%) energy=99
t=12877 A0 noop critical=power(6%) energy=92
t=12881 A0 process critical=power(6%) energy=93
t=12916 A0 deposit critical=power(6%) energy=98
t=12965 A1 noop critical=power(7%) energy=96
t=13003 A0 process critical=power(7%) energy=100
t=13072 A1 process critical=power(6%) energy=100
t=13120 A0 deposit critical=power(6%) energy=100
t=13151 A1 deposit critical=power(7%) energy=100
t=13175 A0 process critical=power(8%) energy=100
t=13217 A1 process critical=power(7%) energy=100
t=13253 A0 deposit critical=power(7%) energy=100
t=13289 A1 deposit critical=power(8%) energy=100
t=13353 A0 process critical=power(8%) energy=100
t=13407 A1 process critical=power(8%) energy=100
t=13435 A0 deposit critical=power(8%) energy=100
t=13492 A1 deposit critical=power(8%) energy=100
t=13523 A1 process critical=power(9%) energy=100
t=13560 A1 deposit critical=power(9%) energy=100
t=13655 A0 gather critical=thermal(9%) energy=100
t=13706 A0 gather critical=power(8%) energy=100
t=13752 A1 gather critical=power(8%) energy=100
t=13767 A0 gather critical=power(8%) energy=99
t=13817 A1 gather critical=power(8%) energy=99
t=13852 A0 gather critical=power(7%) energy=99
t=13905 A1 gather critical=power(7%) energy=98
t=13990 A1 gather critical=power(6%) energy=97
t=14158 A0 noop critical=power(5%) energy=91
t=14182 A0 process critical=power(5%) energy=94
t=14225 A0 deposit critical=power(4%) energy=100
t=14232 A0 process critical=power(6%) energy=100
t=14282 A1 noop critical=power(6%) energy=95
t=14283 A0 deposit critical=power(6%) energy=100
t=14294 A1 process critical=thermal(6%) energy=97
t=14299 A0 process critical=thermal(6%) energy=100
t=14334 A1 deposit critical=thermal(6%) energy=100
t=14375 A0 deposit critical=power(6%) energy=100
t=14386 A1 process critical=power(7%) energy=100
t=14400 A0 process critical=power(7%) energy=100
t=14437 A1 deposit critical=power(7%) energy=100
t=14454 A0 deposit critical=power(6%) energy=100
t=14506 A1 process critical=power(7%) energy=100
t=14586 A1 deposit critical=power(6%) energy=100
t=14640 A1 process critical=power(6%) energy=100
t=14680 A1 deposit critical=power(6%) energy=100
t=14735 A0 gather critical=power(5%) energy=100
t=14756 A0 gather critical=power(5%) energy=100
t=14796 A0 gather critical=power(5%) energy=99
t=14867 A0 gather critical=power(4%) energy=99
t=14924 A1 gather critical=power(4%) energy=100
t=14946 A1 gather critical=power(4%) energy=100
t=14987 A1 gather critical=power(3%) energy=99
t=15008 A1 gather critical=power(3%) energy=99
t=15152 A0 noop critical=power(2%) energy=96
t=15157 A0 process critical=power(2%) energy=97
t=15190 A0 deposit critical=power(2%) energy=100
t=15221 A0 process critical=power(3%) energy=100
t=15285 A1 noop critical=power(3%) energy=94
t=15336 A0 deposit critical=power(2%) energy=100
t=15382 A1 process critical=power(3%) energy=100
t=15393 A0 process critical=power(3%) energy=100
t=15430 A1 deposit critical=power(3%) energy=100
t=15495 A0 deposit critical=power(3%) energy=100
t=15496 A1 process critical=power(4%) energy=100
t=15526 A0 process critical=power(4%) energy=100
t=15586 A1 deposit critical=power(3%) energy=100
t=15613 A0 deposit critical=power(4%) energy=100
t=15648 A1 process critical=power(5%) energy=100
t=15686 A1 deposit critical=power(5%) energy=100
t=15701 A1 process critical=power(5%) energy=100
t=15757 A1 deposit critical=power(5%) energy=100
t=15883 A0 gather critical=power(5%) energy=100
t=15916 A0 gather critical=power(5%) energy=100
t=15948 A0 gather critical=power(4%) energy=99
t=15996 A1 gather critical=power(4%) energy=100
t=16034 A0 gather critical=power(4%) energy=99
t=16104 A1 gather critical=power(3%) energy=100
t=16213 A1 gather critical=power(2%) energy=99
t=16232 A1 gather critical=power(2%) energy=99
t=16414 A0 noop critical=power(1%) energy=92
t=16430 A0 process critical=power(1%) energy=94
t=16468 A0 deposit critical=power(0%) energy=99
t=16508 A1 noop critical=power(2%) energy=95
t=16520 A0 process critical=power(2%) energy=100
t=16548 A1 process critical=power(2%) energy=100
t=16576 A0 deposit critical=power(1%) energy=100
t=16634 A0 process critical=power(2%) energy=100
t=16662 A1 deposit critical=power(2%) energy=100
t=16696 A1 process critical=thermal(2%) energy=100
t=16717 A0 deposit critical=thermal(2%) energy=100
t=16763 A0 process critical=thermal(2%) energy=100
t=16793 A1 deposit critical=thermal(2%) energy=100
t=16835 A0 deposit critical=thermal(2%) energy=100
t=16866 A1 process critical=thermal(2%) energy=100
t=16961 A1 deposit critical=thermal(1%) energy=100
t=16980 A1 process critical=thermal(1%) energy=100
t=17023 A1 deposit critical=thermal(1%) energy=100
t=17087 A0 gather critical=thermal(1%) energy=100
t=17115 A0 gather critical=thermal(1%) energy=99
t=17142 A0 gather critical=thermal(1%) energy=98
t=17166 A0 gather critical=thermal(1%) energy=97
t=17230 A1 gather critical=thermal(0%) energy=100
t=17268 A1 gather critical=thermal(0%) energy=99
t=17310 A1 gather critical=thermal(0%) energy=98
t=17372 A1 gather critical=thermal(0%) energy=97
t=17539 A0 noop critical=thermal(0%) energy=92
t=17575 A0 process critical=thermal(0%) energy=93
t=17617 A0 deposit critical=thermal(0%) energy=94
t=17700 A1 noop critical=power(0%) energy=99
t=17751 A0 process critical=power(0%) energy=100
t=17796 A1 process critical=power(0%) energy=100
t=17911 A0 deposit critical=power(0%) energy=100
t=17922 A1 deposit critical=power(0%) energy=100
t=17956 A0 process critical=power(0%) energy=100
t=17969 A1 process critical=power(0%) energy=100
