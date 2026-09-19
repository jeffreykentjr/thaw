## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k8/s1_a1 controller=heuristic condition=heuristic_L0_k8 config=level0_1x arm=k8 K=8 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=26.07 cv=1.73 dispatches=691 log_steps=594 deposits(bin)=180
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9641 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=33 (OBS t=2006) I=100.0
t=3600 20% T=30 P=27 B=30 (OBS t=3503) I=100.0
t=5400 30% T=46 P=39 B=43 (OBS t=5501) I=100.0
t=7200 40% T=41 P=45 B=46 (OBS t=7001) I=100.0
t=9000 50% T=50 P=47 B=44 (OBS t=9010) I=100.0
t=10800 60% T=46 P=46 B=51 (OBS t=11003) I=100.0
t=12600 70% T=47 P=47 B=48 (OBS t=12509) I=100.0
t=14400 80% T=59 P=41 B=51 (OBS t=14500) I=100.0
t=16200 90% T=53 P=50 B=48 (OBS t=16000) I=100.0
t=18000 100% T=61 P=52 B=50 (OBS t=18001) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=504 biofilter first <= 25% (controller critical= readout)
t=1351 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-646 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=646-1559 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1559-2266 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2266-2894 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 25t in 1 spans
t=2894-3831 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 44t in 1 spans
t=3831-4532 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4532-5452 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5452-6137 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6137-7053 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 30t in 1 spans
t=7053-7698 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 25t in 1 spans
t=7698-8397 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 25t in 1 spans
t=8397-9085 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9085-9993 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=9993-10695 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10695-11187 A0.C15 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=11187-11692 A0.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11692-12387 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12387-13044 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 59t in 2 spans
t=13044-13954 A0.C19 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=13954-14688 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=14688-15379 A0.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15379-16305 A0.C22 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=16305-17002 A0.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 30t in 1 spans
t=17002-17693 A0.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=17693-18000 A0.C25 Z0>Z1 229t | gather x3 Z1(B/T)x3
t=0-18000 A0 SUMMARY cycles=25 gathers/trip={1: 1, 2: 1, 3: 1, 4: 22} zone_lanes={'T': 18, 'B/T': 31, 'P': 45} mean_cycle=719t idle=238t (1.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 94, 'noop': 24, 'process': 91, 'deposit': 91}
t=34-669 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=669-1585 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 25t in 1 spans
t=1585-2294 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2294-2921 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=2921-3855 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 62t in 2 spans
t=3855-4546 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4546-5475 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=5475-5983 A1.C8 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=5983-6666 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6666-7578 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 27t in 1 spans
t=7578-8121 A1.C11 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=8121-8841 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=8841-9748 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=9748-10465 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10465-11114 A1.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 26t in 1 spans
t=11114-11813 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=11813-12372 A1.C17 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=12372-13071 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 34t in 1 spans
t=13071-13990 A1.C19 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=13990-14472 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14472-15181 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=15181-15899 A1.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 33t in 1 spans
t=15899-16780 A1.C23 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=16780-17448 A1.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=17448-18000 A1.C25 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=0-18000 A1 SUMMARY cycles=25 gathers/trip={1: 2, 2: 2, 3: 1, 4: 20} zone_lanes={'T': 15, 'B/T': 28, 'P': 46} mean_cycle=719t idle=207t (1.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 89, 'noop': 25, 'process': 89, 'deposit': 89}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17655-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17655 A0 deposit critical=biofilter(51%) energy=100
t=17665 A1 gather critical=biofilter(51%) energy=100
t=17904 A1 noop critical=biofilter(50%) energy=90
t=17911 A1 process critical=biofilter(50%) energy=92
t=17946 A1 deposit critical=biofilter(50%) energy=96
t=17950 A0 gather critical=biofilter(50%) energy=100
t=17957 A1 process critical=biofilter(50%) energy=98
t=17969 A0 gather critical=biofilter(50%) energy=99
t=17985 A0 gather critical=biofilter(50%) energy=99
t=17992 A1 deposit critical=biofilter(50%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=60 {'move_to': 2, 'gather': 22, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=48 | per-agent A0:31 A1:29
t=1800-3600 log_steps=56 {'gather': 18, 'noop': 5, 'process': 17, 'deposit': 16} bin_action_starts=45 | per-agent A0:28 A1:28
t=3600-5400 log_steps=64 {'noop': 5, 'deposit': 21, 'process': 22, 'gather': 16} bin_action_starts=46 | per-agent A0:32 A1:32
t=5400-7200 log_steps=51 {'deposit': 16, 'process': 14, 'gather': 17, 'noop': 4} bin_action_starts=42 | per-agent A0:27 A1:24
t=7200-9000 log_steps=65 {'gather': 18, 'noop': 6, 'process': 21, 'deposit': 20} bin_action_starts=49 | per-agent A0:36 A1:29
t=9000-10800 log_steps=59 {'deposit': 18, 'process': 17, 'gather': 20, 'noop': 4} bin_action_starts=47 | per-agent A0:29 A1:30
t=10800-12600 log_steps=63 {'gather': 21, 'noop': 6, 'process': 18, 'deposit': 18} bin_action_starts=50 | per-agent A0:28 A1:35
t=12600-14400 log_steps=50 {'gather': 14, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:24
t=14400-16200 log_steps=63 {'noop': 6, 'process': 20, 'deposit': 19, 'gather': 18} bin_action_starts=46 | per-agent A0:32 A1:31
t=16200-18000 log_steps=63 {'gather': 19, 'deposit': 20, 'process': 19, 'noop': 5} bin_action_starts=48 | per-agent A0:32 A1:31
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:2 3000:1 4000:1 5000:2 6000:1 7000:1 8000:1 9000:1 10000:3 11000:2 12000:9 13000:2 15000:5 16000:1 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 32/183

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
t=899 A0 gather critical=biofilter(18%) energy=100
t=922 A1 gather critical=biofilter(18%) energy=100
t=935 A0 gather critical=biofilter(18%) energy=99
t=938 A1 gather critical=biofilter(18%) energy=99
t=957 A0 gather critical=biofilter(18%) energy=99
t=973 A1 gather critical=biofilter(18%) energy=99
t=980 A0 gather critical=biofilter(18%) energy=98
t=996 A1 gather critical=biofilter(18%) energy=98
t=1351 A0 noop critical=power(17%) energy=90
t=1355 A0 process critical=power(17%) energy=91
t=1366 A1 noop critical=power(17%) energy=91
t=1372 A1 process critical=power(17%) energy=92
t=1396 A0 deposit critical=power(16%) energy=96
t=1405 A0 process critical=power(16%) energy=97
t=1421 A1 deposit critical=power(16%) energy=99
t=1427 A1 process critical=power(16%) energy=99
t=1447 A0 deposit critical=power(16%) energy=100
t=1451 A0 process critical=power(16%) energy=100
t=1468 A1 deposit critical=power(16%) energy=100
t=1476 A1 process critical=power(16%) energy=100
t=1488 A0 deposit critical=power(16%) energy=100
t=1497 A0 process critical=power(16%) energy=100
t=1513 A1 deposit critical=power(16%) energy=100
t=1525 A1 process critical=power(16%) energy=100
t=1532 A0 deposit critical=power(16%) energy=100
t=1562 A1 deposit critical=power(15%) energy=100
t=1736 A0 gather critical=power(14%) energy=100
t=1760 A0 gather critical=power(14%) energy=100
t=1765 A1 gather critical=power(14%) energy=100
t=1777 A0 gather critical=power(14%) energy=99
t=1783 A1 gather critical=power(14%) energy=100
t=1796 A0 gather critical=power(14%) energy=99
t=1800 A1 gather critical=power(14%) energy=99
t=1833 A1 gather critical=power(14%) energy=99
t=2047 A0 noop critical=power(12%) energy=91
t=2056 A0 process critical=power(12%) energy=92
t=2083 A1 noop critical=power(12%) energy=91
t=2093 A1 process critical=power(12%) energy=92
t=2105 A0 deposit critical=power(12%) energy=99
t=2110 A0 process critical=power(15%) energy=99
t=2128 A1 deposit critical=power(15%) energy=97
t=2135 A1 process critical=power(18%) energy=98
t=2150 A0 deposit critical=power(18%) energy=100
t=2158 A0 process critical=power(21%) energy=100
t=2172 A1 deposit critical=power(21%) energy=100
t=2178 A1 process critical=power(24%) energy=100
t=2192 A0 deposit critical=power(24%) energy=100
t=2206 A0 process critical=thermal(26%) energy=100
t=2217 A1 deposit critical=thermal(26%) energy=100
t=2226 A1 process critical=thermal(26%) energy=100
t=2238 A0 deposit critical=thermal(26%) energy=100
t=2266 A1 deposit critical=thermal(26%) energy=100
t=2412 A0 gather critical=thermal(25%) energy=100
t=2431 A0 gather critical=thermal(25%) energy=99
t=2435 A1 gather critical=thermal(25%) energy=100
t=2448 A0 gather critical=thermal(25%) energy=98
t=2457 A1 gather critical=thermal(25%) energy=99
t=2474 A0 gather critical=thermal(25%) energy=97
t=2477 A1 gather critical=thermal(25%) energy=98
t=2504 A1 gather critical=thermal(25%) energy=97
t=2691 A0 noop critical=thermal(24%) energy=90
t=2702 A0 process critical=thermal(24%) energy=92
t=2725 A1 noop critical=thermal(24%) energy=90
t=2728 A1 process critical=thermal(24%) energy=91
t=2733 A0 deposit critical=thermal(24%) energy=96
t=2741 A0 process critical=thermal(26%) energy=97
t=2768 A1 deposit critical=thermal(26%) energy=96
t=2775 A1 process critical=thermal(27%) energy=97
t=2783 A0 deposit critical=thermal(27%) energy=100
t=2796 A0 process critical=thermal(28%) energy=100
t=2807 A1 deposit critical=thermal(27%) energy=100
t=2813 A1 process critical=thermal(28%) energy=100
t=2828 A0 deposit critical=thermal(28%) energy=100
t=2829 A0 process critical=thermal(29%) energy=100
t=2848 A1 deposit critical=thermal(29%) energy=100
t=2860 A1 process critical=thermal(30%) energy=100
t=2868 A0 deposit critical=thermal(30%) energy=100
t=2891 A1 deposit critical=biofilter(31%) energy=100
t=3151 A0 gather critical=power(30%) energy=100
t=3168 A0 gather critical=power(30%) energy=99
t=3173 A1 gather critical=power(29%) energy=100
t=3185 A0 gather critical=power(29%) energy=99
t=3192 A1 gather critical=power(29%) energy=99
t=3209 A0 gather critical=power(29%) energy=98
t=3219 A1 gather critical=power(29%) energy=99
t=3239 A1 gather critical=power(29%) energy=98
t=3581 A0 noop critical=power(27%) energy=90
t=3586 A0 process critical=power(27%) energy=91
t=3616 A1 noop critical=power(27%) energy=91
t=3630 A0 deposit critical=power(27%) energy=97
t=3649 A1 process critical=power(27%) energy=96
t=3660 A0 process critical=power(26%) energy=100
t=3680 A1 deposit critical=power(26%) energy=100
t=3697 A1 process critical=power(26%) energy=100
t=3707 A0 deposit critical=power(26%) energy=100
t=3714 A0 process critical=power(26%) energy=100
t=3729 A1 deposit critical=power(26%) energy=100
t=3732 A1 process critical=power(26%) energy=100
t=3756 A0 deposit critical=power(26%) energy=100
t=3763 A0 process critical=power(26%) energy=100
t=3772 A1 deposit critical=power(26%) energy=100
t=3776 A1 process critical=power(26%) energy=100
t=3797 A0 deposit critical=power(26%) energy=100
t=3825 A1 deposit critical=power(25%) energy=100
t=4015 A0 gather critical=power(24%) energy=100
t=4026 A1 gather critical=power(24%) energy=100
t=4039 A0 gather critical=power(24%) energy=100
t=4046 A1 gather critical=power(24%) energy=100
t=4055 A0 gather critical=power(24%) energy=99
t=4064 A1 gather critical=power(24%) energy=99
t=4073 A0 gather critical=power(24%) energy=99
t=4083 A1 gather critical=power(24%) energy=99
t=4332 A0 noop critical=power(22%) energy=92
t=4340 A1 noop critical=power(22%) energy=91
t=4350 A0 process critical=power(22%) energy=94
t=4354 A1 process critical=power(22%) energy=93
t=4384 A0 deposit critical=power(22%) energy=99
t=4389 A1 deposit critical=power(25%) energy=98
t=4397 A0 process critical=power(28%) energy=100
t=4405 A1 process critical=power(28%) energy=100
t=4434 A0 deposit critical=power(28%) energy=100
t=4436 A0 process critical=biofilter(28%) energy=100
t=4441 A1 deposit critical=biofilter(28%) energy=100
t=4454 A1 process critical=biofilter(28%) energy=100
t=4467 A0 deposit critical=biofilter(28%) energy=100
t=4471 A0 process critical=biofilter(28%) energy=100
t=4485 A1 deposit critical=biofilter(28%) energy=100
t=4489 A1 process critical=biofilter(28%) energy=100
t=4507 A0 deposit critical=biofilter(28%) energy=100
t=4524 A1 deposit critical=biofilter(28%) energy=100
t=4785 A0 gather critical=biofilter(28%) energy=100
t=4806 A1 gather critical=biofilter(28%) energy=100
t=4815 A0 gather critical=biofilter(28%) energy=99
t=4828 A1 gather critical=biofilter(28%) energy=99
t=4839 A0 gather critical=biofilter(28%) energy=99
t=4853 A1 gather critical=biofilter(28%) energy=99
t=4863 A0 gather critical=biofilter(28%) energy=98
t=4878 A1 gather critical=biofilter(28%) energy=98
t=5251 A0 noop critical=biofilter(27%) energy=91
t=5263 A1 noop critical=biofilter(27%) energy=92
t=5274 A0 process critical=biofilter(27%) energy=95
t=5284 A1 process critical=biofilter(27%) energy=95
t=5305 A0 deposit critical=biofilter(27%) energy=99
t=5316 A0 process critical=biofilter(29%) energy=100
t=5326 A1 deposit critical=biofilter(29%) energy=100
t=5330 A1 process critical=biofilter(31%) energy=100
t=5350 A0 deposit critical=biofilter(31%) energy=100
t=5355 A0 process critical=biofilter(33%) energy=100
t=5368 A1 deposit critical=biofilter(33%) energy=100
t=5376 A1 process critical=biofilter(35%) energy=100
t=5386 A0 deposit critical=biofilter(35%) energy=100
t=5387 A0 process critical=biofilter(37%) energy=100
t=5410 A1 deposit critical=biofilter(37%) energy=100
t=5411 A1 process critical=biofilter(39%) energy=100
t=5424 A0 deposit critical=biofilter(39%) energy=100
t=5447 A1 deposit critical=power(40%) energy=100
t=5625 A0 gather critical=power(38%) energy=100
t=5644 A0 gather critical=power(38%) energy=100
t=5661 A1 gather critical=power(38%) energy=100
t=5672 A0 gather critical=power(38%) energy=99
t=5692 A0 gather critical=power(38%) energy=99
t=5902 A1 noop critical=power(37%) energy=91
t=5915 A1 process critical=power(37%) energy=93
t=5939 A0 noop critical=power(36%) energy=90
t=5942 A0 process critical=power(36%) energy=91
t=5954 A1 deposit critical=power(36%) energy=98
t=5976 A0 deposit critical=power(39%) energy=95
t=5984 A0 process critical=biofilter(42%) energy=96
t=6020 A0 deposit critical=biofilter(42%) energy=100
t=6028 A0 process critical=biofilter(42%) energy=100
t=6059 A0 deposit critical=biofilter(42%) energy=100
t=6070 A0 process critical=biofilter(42%) energy=100
t=6111 A0 deposit critical=biofilter(41%) energy=100
t=6157 A1 gather critical=biofilter(41%) energy=100
t=6175 A1 gather critical=biofilter(41%) energy=100
t=6194 A1 gather critical=biofilter(41%) energy=99
t=6214 A1 gather critical=biofilter(41%) energy=99
t=6390 A0 gather critical=biofilter(41%) energy=100
t=6419 A0 gather critical=biofilter(41%) energy=99
t=6442 A0 gather critical=biofilter(41%) energy=99
t=6460 A0 gather critical=biofilter(41%) energy=98
t=6475 A1 noop critical=biofilter(41%) energy=92
t=6490 A1 process critical=biofilter(41%) energy=94
t=6521 A1 deposit critical=biofilter(41%) energy=98
t=6530 A1 process critical=biofilter(41%) energy=99
t=6563 A1 deposit critical=biofilter(41%) energy=100
t=6567 A1 process critical=biofilter(41%) energy=100
t=6598 A1 deposit critical=biofilter(41%) energy=100
t=6607 A1 process critical=biofilter(41%) energy=100
t=6643 A1 deposit critical=biofilter(41%) energy=100
t=6834 A0 noop critical=biofilter(40%) energy=92
t=6835 A0 process critical=biofilter(40%) energy=92
t=6879 A0 deposit critical=biofilter(40%) energy=98
t=6885 A0 process critical=thermal(41%) energy=99
t=6922 A1 gather critical=thermal(41%) energy=100
t=6936 A0 deposit critical=thermal(41%) energy=100
t=6945 A0 process critical=thermal(41%) energy=100
t=6948 A1 gather critical=thermal(41%) energy=99
t=6973 A1 gather critical=thermal(41%) energy=99
t=6976 A0 deposit critical=thermal(41%) energy=100
t=6983 A0 process critical=thermal(41%) energy=100
t=6990 A1 gather critical=thermal(41%) energy=98
t=7025 A0 deposit critical=thermal(41%) energy=100
t=7203 A0 gather critical=thermal(40%) energy=100
t=7226 A0 gather critical=thermal(40%) energy=99
t=7250 A0 gather critical=thermal(40%) energy=98
t=7267 A0 gather critical=thermal(40%) energy=97
t=7370 A1 noop critical=thermal(39%) energy=91
t=7380 A1 process critical=thermal(39%) energy=92
t=7411 A1 deposit critical=thermal(39%) energy=96
t=7416 A1 process critical=thermal(42%) energy=97
t=7449 A1 deposit critical=thermal(42%) energy=100
t=7455 A1 process critical=power(42%) energy=100
t=7481 A0 noop critical=power(42%) energy=90
t=7495 A0 process critical=power(42%) energy=92
t=7502 A1 deposit critical=power(42%) energy=100
t=7512 A1 process critical=power(42%) energy=100
t=7532 A0 deposit critical=power(42%) energy=97
t=7539 A0 process critical=power(42%) energy=98
t=7550 A1 deposit critical=power(42%) energy=100
t=7571 A0 deposit critical=power(41%) energy=100
t=7583 A0 process critical=power(41%) energy=100
t=7628 A0 deposit critical=power(41%) energy=100
t=7638 A0 process critical=power(41%) energy=100
t=7670 A0 deposit critical=power(41%) energy=100
t=7749 A1 gather critical=power(40%) energy=100
t=7772 A1 gather critical=power(40%) energy=100
t=7872 A0 gather critical=power(40%) energy=100
t=7892 A0 gather critical=power(39%) energy=100
t=7911 A0 gather critical=power(39%) energy=99
t=7933 A0 gather critical=power(39%) energy=99
t=8008 A1 noop critical=power(39%) energy=90
t=8022 A1 process critical=power(39%) energy=92
t=8060 A1 deposit critical=power(38%) energy=97
t=8061 A1 process critical=power(41%) energy=97
t=8094 A1 deposit critical=power(41%) energy=100
t=8179 A0 noop critical=power(42%) energy=91
t=8194 A0 process critical=power(42%) energy=93
t=8229 A0 deposit critical=power(41%) energy=98
t=8232 A0 process critical=power(42%) energy=98
t=8269 A0 deposit critical=power(42%) energy=100
t=8279 A0 process critical=power(43%) energy=100
t=8299 A1 gather critical=power(43%) energy=100
t=8311 A0 deposit critical=power(43%) energy=100
t=8322 A0 process critical=power(44%) energy=100
t=8328 A1 gather critical=power(44%) energy=100
t=8353 A1 gather critical=power(44%) energy=99
t=8366 A0 deposit critical=power(44%) energy=100
t=8382 A1 gather critical=power(44%) energy=99
t=8575 A0 gather critical=power(43%) energy=100
t=8592 A0 gather critical=power(43%) energy=100
t=8610 A0 gather critical=power(43%) energy=99
t=8625 A1 noop critical=power(43%) energy=90
t=8631 A0 gather critical=power(43%) energy=99
t=8637 A1 process critical=power(43%) energy=92
t=8673 A1 deposit critical=power(43%) energy=97
t=8680 A1 process critical=power(44%) energy=98
t=8718 A1 deposit critical=power(43%) energy=100
t=8723 A1 process critical=power(44%) energy=100
t=8766 A1 deposit critical=power(44%) energy=100
t=8771 A1 process critical=biofilter(45%) energy=100
t=8809 A1 deposit critical=biofilter(45%) energy=100
t=8877 A0 noop critical=biofilter(45%) energy=91
t=8887 A0 process critical=biofilter(45%) energy=92
t=8923 A0 deposit critical=biofilter(45%) energy=97
t=8932 A0 process critical=biofilter(45%) energy=98
t=8972 A0 deposit critical=biofilter(45%) energy=100
t=8978 A0 process critical=biofilter(45%) energy=100
t=9010 A0 deposit critical=biofilter(44%) energy=100
t=9022 A0 process critical=biofilter(44%) energy=100
t=9053 A0 deposit critical=biofilter(44%) energy=100
t=9098 A1 gather critical=biofilter(44%) energy=100
t=9129 A1 gather critical=biofilter(44%) energy=99
t=9151 A1 gather critical=biofilter(44%) energy=99
t=9172 A1 gather critical=biofilter(44%) energy=98
t=9344 A0 gather critical=biofilter(44%) energy=100
t=9362 A0 gather critical=biofilter(44%) energy=99
t=9381 A0 gather critical=biofilter(44%) energy=99
t=9404 A0 gather critical=biofilter(44%) energy=98
t=9543 A1 noop critical=biofilter(44%) energy=91
t=9553 A1 process critical=biofilter(44%) energy=93
t=9585 A1 deposit critical=biofilter(43%) energy=97
t=9586 A1 process critical=power(45%) energy=97
t=9622 A1 deposit critical=power(45%) energy=100
t=9627 A1 process critical=power(45%) energy=100
t=9668 A1 deposit critical=power(45%) energy=100
t=9679 A1 process critical=power(44%) energy=100
t=9714 A1 deposit critical=power(44%) energy=100
t=9771 A0 noop critical=power(44%) energy=90
t=9780 A0 process critical=power(44%) energy=91
t=9817 A0 deposit critical=power(44%) energy=96
t=9822 A0 process critical=power(44%) energy=97
t=9861 A0 deposit critical=power(43%) energy=100
t=9871 A0 process critical=power(43%) energy=100
t=9905 A0 deposit critical=power(43%) energy=100
t=9919 A0 process critical=power(43%) energy=100
t=9936 A1 gather critical=power(43%) energy=100
t=9961 A0 deposit critical=power(43%) energy=100
t=9969 A1 gather critical=power(43%) energy=100
t=9988 A1 gather critical=power(43%) energy=99
t=10009 A1 gather critical=power(42%) energy=99
t=10165 A0 gather critical=power(41%) energy=100
t=10189 A0 gather critical=power(41%) energy=100
t=10209 A0 gather critical=power(41%) energy=99
t=10232 A0 gather critical=power(41%) energy=99
t=10266 A1 noop critical=power(41%) energy=91
t=10277 A1 process critical=power(41%) energy=93
t=10312 A1 deposit critical=power(41%) energy=97
t=10318 A1 process critical=power(44%) energy=98
t=10349 A1 deposit critical=power(43%) energy=100
t=10358 A1 process critical=power(44%) energy=100
t=10398 A1 deposit critical=power(44%) energy=100
t=10405 A1 process critical=thermal(45%) energy=100
t=10441 A1 deposit critical=power(45%) energy=100
t=10482 A0 noop critical=thermal(45%) energy=91
t=10488 A0 process critical=thermal(45%) energy=92
t=10526 A0 deposit critical=thermal(45%) energy=97
t=10541 A0 process critical=thermal(44%) energy=99
t=10575 A0 deposit critical=thermal(44%) energy=100
t=10581 A0 process critical=thermal(44%) energy=100
t=10613 A1 gather critical=thermal(44%) energy=100
t=10620 A0 deposit critical=thermal(44%) energy=100
t=10628 A0 process critical=thermal(44%) energy=100
t=10632 A1 gather critical=thermal(44%) energy=99
t=10652 A1 gather critical=thermal(44%) energy=98
t=10664 A0 deposit critical=thermal(44%) energy=100
t=10684 A1 gather critical=thermal(44%) energy=97
t=10836 A0 gather critical=thermal(43%) energy=100
t=10864 A0 gather critical=thermal(43%) energy=99
t=10895 A1 noop critical=thermal(43%) energy=90
t=10908 A1 process critical=thermal(43%) energy=92
t=10941 A1 deposit critical=thermal(43%) energy=97
t=10947 A1 process critical=thermal(45%) energy=97
t=10989 A1 deposit critical=thermal(45%) energy=100
t=11003 A1 process critical=thermal(46%) energy=100
t=11037 A1 deposit critical=thermal(46%) energy=100
t=11050 A1 process critical=power(46%) energy=100
t=11066 A0 noop critical=power(46%) energy=91
t=11076 A0 process critical=power(46%) energy=92
t=11086 A1 deposit critical=power(46%) energy=100
t=11110 A0 deposit critical=power(46%) energy=97
t=11117 A0 process critical=power(46%) energy=98
t=11160 A0 deposit critical=power(45%) energy=100
t=11288 A1 gather critical=power(45%) energy=100
t=11309 A1 gather critical=power(44%) energy=100
t=11336 A1 gather critical=power(44%) energy=99
t=11353 A1 gather critical=power(44%) energy=99
t=11365 A0 gather critical=power(44%) energy=100
t=11606 A1 noop critical=power(43%) energy=92
t=11612 A0 noop critical=power(43%) energy=92
t=11624 A1 process critical=power(43%) energy=94
t=11630 A0 process critical=power(42%) energy=95
t=11660 A1 deposit critical=power(42%) energy=99
t=11661 A0 deposit critical=power(44%) energy=99
t=11665 A1 process critical=power(45%) energy=100
t=11698 A1 deposit critical=power(45%) energy=100
t=11699 A1 process critical=power(46%) energy=100
t=11739 A1 deposit critical=power(46%) energy=100
t=11750 A1 process critical=power(47%) energy=100
t=11782 A1 deposit critical=power(47%) energy=100
t=11868 A0 gather critical=thermal(46%) energy=100
t=11894 A0 gather critical=thermal(46%) energy=100
t=11913 A0 gather critical=thermal(46%) energy=99
t=11931 A0 gather critical=thermal(46%) energy=99
t=11961 A1 gather critical=thermal(46%) energy=100
t=11978 A1 gather critical=thermal(46%) energy=99
t=12010 A1 gather critical=thermal(46%) energy=98
t=12186 A0 noop critical=power(45%) energy=91
t=12190 A0 process critical=power(45%) energy=91
t=12215 A1 noop critical=power(45%) energy=90
t=12221 A1 process critical=power(45%) energy=91
t=12225 A0 deposit critical=power(45%) energy=96
t=12234 A0 process critical=thermal(45%) energy=97
t=12254 A1 deposit critical=thermal(45%) energy=95
t=12268 A1 process critical=power(46%) energy=97
t=12277 A0 deposit critical=power(46%) energy=100
t=12284 A0 process critical=thermal(46%) energy=100
t=12303 A1 deposit critical=thermal(46%) energy=100
t=12308 A1 process critical=power(46%) energy=100
t=12319 A0 deposit critical=power(46%) energy=100
t=12327 A0 process critical=thermal(47%) energy=100
t=12346 A1 deposit critical=thermal(47%) energy=100
t=12359 A0 deposit critical=power(47%) energy=100
t=12531 A0 gather critical=power(47%) energy=100
t=12543 A1 gather critical=power(47%) energy=100
t=12556 A0 gather critical=power(47%) energy=99
t=12565 A1 gather critical=power(47%) energy=100
t=12574 A0 gather critical=power(47%) energy=98
t=12585 A1 gather critical=power(47%) energy=99
t=12597 A0 gather critical=power(47%) energy=97
t=12612 A1 gather critical=power(46%) energy=99
t=12822 A0 noop critical=power(45%) energy=91
t=12827 A0 process critical=power(45%) energy=92
t=12859 A1 noop critical=power(45%) energy=91
t=12865 A0 deposit critical=power(45%) energy=97
t=12871 A1 process critical=power(45%) energy=92
t=12884 A0 process critical=power(45%) energy=100
t=12905 A1 deposit critical=power(45%) energy=97
t=12915 A1 process critical=thermal(47%) energy=98
t=12921 A0 deposit critical=power(47%) energy=100
t=12923 A0 process critical=power(47%) energy=100
t=12947 A1 deposit critical=power(46%) energy=100
t=12952 A1 process critical=power(47%) energy=100
t=12957 A0 deposit critical=power(47%) energy=100
t=12962 A0 process critical=power(47%) energy=100
t=12993 A1 deposit critical=power(47%) energy=100
t=13008 A0 deposit critical=biofilter(48%) energy=100
t=13016 A1 process critical=biofilter(48%) energy=100
t=13049 A1 deposit critical=biofilter(48%) energy=100
t=13296 A0 gather critical=biofilter(47%) energy=100
t=13313 A0 gather critical=biofilter(47%) energy=99
t=13329 A1 gather critical=biofilter(47%) energy=100
t=13344 A0 gather critical=power(47%) energy=99
t=13362 A1 gather critical=power(47%) energy=99
t=13370 A0 gather critical=power(47%) energy=98
t=13385 A1 gather critical=power(47%) energy=99
t=13411 A1 gather critical=power(47%) energy=98
t=13747 A0 noop critical=power(44%) energy=91
t=13758 A0 process critical=power(44%) energy=92
t=13786 A1 noop critical=power(44%) energy=91
t=13791 A1 process critical=power(44%) energy=91
t=13798 A0 deposit critical=power(44%) energy=98
t=13806 A0 process critical=power(44%) energy=99
t=13827 A1 deposit critical=power(44%) energy=96
t=13833 A1 process critical=power(44%) energy=97
t=13837 A0 deposit critical=power(44%) energy=100
t=13844 A0 process critical=power(44%) energy=100
t=13873 A1 deposit critical=power(44%) energy=100
t=13881 A1 process critical=power(44%) energy=100
t=13885 A0 deposit critical=power(44%) energy=100
t=13888 A0 process critical=power(44%) energy=100
t=13916 A1 deposit critical=power(43%) energy=100
t=13923 A1 process critical=power(43%) energy=100
t=13933 A0 deposit critical=power(43%) energy=100
t=13961 A1 deposit critical=power(43%) energy=100
t=14132 A0 gather critical=power(42%) energy=100
t=14151 A0 gather critical=power(42%) energy=100
t=14168 A1 gather critical=power(42%) energy=100
t=14180 A0 gather critical=power(42%) energy=99
t=14205 A0 gather critical=power(42%) energy=99
t=14402 A1 noop critical=power(40%) energy=90
t=14414 A1 process critical=power(40%) energy=92
t=14446 A1 deposit critical=power(40%) energy=96
t=14465 A0 noop critical=power(41%) energy=92
t=14476 A0 process critical=power(41%) energy=93
t=14511 A0 deposit critical=power(41%) energy=98
t=14526 A0 process critical=power(44%) energy=100
t=14565 A0 deposit critical=power(43%) energy=100
t=14569 A0 process critical=power(44%) energy=100
t=14606 A0 deposit critical=power(44%) energy=100
t=14620 A0 process critical=power(45%) energy=100
t=14648 A1 gather critical=power(45%) energy=100
t=14661 A0 deposit critical=power(45%) energy=100
t=14681 A1 gather critical=power(46%) energy=100
t=14700 A1 gather critical=power(46%) energy=99
t=14720 A1 gather critical=power(45%) energy=99
t=14861 A0 gather critical=power(45%) energy=100
t=14886 A0 gather critical=power(44%) energy=100
t=14906 A0 gather critical=power(44%) energy=99
t=14924 A0 gather critical=power(44%) energy=99
t=14974 A1 noop critical=power(44%) energy=91
t=14980 A1 process critical=power(44%) energy=91
t=15018 A1 deposit critical=power(44%) energy=96
t=15033 A1 process critical=power(45%) energy=99
t=15074 A1 deposit critical=power(44%) energy=100
t=15086 A1 process critical=power(45%) energy=100
t=15118 A1 deposit critical=power(45%) energy=100
t=15124 A1 process critical=power(46%) energy=100
t=15158 A1 deposit critical=power(46%) energy=100
t=15170 A0 noop critical=power(47%) energy=91
t=15178 A0 process critical=power(47%) energy=92
t=15213 A0 deposit critical=power(46%) energy=96
t=15218 A0 process critical=power(47%) energy=97
t=15253 A0 deposit critical=power(47%) energy=100
t=15267 A0 process critical=power(48%) energy=100
t=15300 A0 deposit critical=power(48%) energy=100
t=15313 A0 process critical=power(49%) energy=100
t=15348 A0 deposit critical=power(49%) energy=100
t=15364 A1 gather critical=biofilter(50%) energy=100
t=15387 A1 gather critical=power(49%) energy=100
t=15408 A1 gather critical=power(49%) energy=99
t=15427 A1 gather critical=power(49%) energy=99
t=15634 A0 gather critical=power(48%) energy=100
t=15655 A0 gather critical=power(48%) energy=99
t=15682 A1 noop critical=power(48%) energy=91
t=15690 A0 gather critical=power(48%) energy=99
t=15692 A1 process critical=power(48%) energy=93
t=15708 A0 gather critical=power(47%) energy=98
t=15735 A1 deposit critical=power(47%) energy=99
t=15755 A1 process critical=power(48%) energy=100
t=15793 A1 deposit critical=power(48%) energy=100
t=15797 A1 process critical=biofilter(49%) energy=100
t=15832 A1 deposit critical=power(49%) energy=100
t=15833 A1 process critical=biofilter(49%) energy=100
t=15871 A1 deposit critical=biofilter(49%) energy=100
t=16100 A0 noop critical=biofilter(48%) energy=91
t=16108 A0 process critical=biofilter(48%) energy=92
t=16142 A0 deposit critical=biofilter(48%) energy=96
t=16149 A0 process critical=biofilter(48%) energy=97
t=16151 A1 gather critical=biofilter(48%) energy=100
t=16175 A1 gather critical=biofilter(48%) energy=99
t=16189 A0 deposit critical=biofilter(48%) energy=100
t=16199 A0 process critical=biofilter(48%) energy=100
t=16210 A1 gather critical=biofilter(48%) energy=99
t=16226 A1 gather critical=biofilter(48%) energy=98
t=16235 A0 deposit critical=biofilter(48%) energy=100
t=16236 A0 process critical=biofilter(48%) energy=100
t=16278 A0 deposit critical=power(48%) energy=100
t=16481 A0 gather critical=power(47%) energy=100
t=16499 A0 gather critical=power(47%) energy=100
t=16529 A0 gather critical=power(46%) energy=99
t=16550 A0 gather critical=power(46%) energy=99
t=16594 A1 noop critical=power(46%) energy=90
t=16603 A1 process critical=power(46%) energy=91
t=16636 A1 deposit critical=power(46%) energy=96
t=16640 A1 process critical=power(46%) energy=96
t=16672 A1 deposit critical=power(45%) energy=100
t=16680 A1 process critical=power(45%) energy=100
t=16715 A1 deposit critical=power(45%) energy=100
t=16722 A1 process critical=power(45%) energy=100
t=16756 A1 deposit critical=power(45%) energy=100
t=16798 A0 noop critical=power(45%) energy=91
t=16809 A0 process critical=power(45%) energy=93
t=16840 A0 deposit critical=power(44%) energy=97
t=16844 A0 process critical=power(46%) energy=97
t=16879 A0 deposit critical=power(46%) energy=100
t=16885 A0 process critical=power(47%) energy=100
t=16919 A0 deposit critical=power(47%) energy=100
t=16922 A0 process critical=power(48%) energy=100
t=16962 A1 gather critical=power(48%) energy=100
t=16975 A0 deposit critical=power(48%) energy=100
t=16991 A1 gather critical=power(49%) energy=100
t=17009 A1 gather critical=power(48%) energy=99
t=17026 A1 gather critical=power(48%) energy=99
t=17181 A0 gather critical=power(47%) energy=100
t=17199 A0 gather critical=power(47%) energy=100
t=17220 A0 gather critical=power(47%) energy=99
t=17241 A0 gather critical=power(47%) energy=99
t=17270 A1 noop critical=power(47%) energy=90
t=17276 A1 process critical=power(47%) energy=91
t=17307 A1 deposit critical=power(47%) energy=95
t=17308 A1 process critical=power(48%) energy=95
t=17340 A1 deposit critical=power(47%) energy=100
t=17346 A1 process critical=power(48%) energy=100
t=17381 A1 deposit critical=power(48%) energy=100
t=17387 A1 process critical=power(49%) energy=100
t=17423 A1 deposit critical=power(49%) energy=100
t=17485 A0 noop critical=power(49%) energy=90
t=17493 A0 process critical=power(49%) energy=91
t=17529 A0 deposit critical=power(49%) energy=96
t=17536 A0 process critical=power(50%) energy=97
t=17570 A0 deposit critical=power(50%) energy=100
t=17575 A0 process critical=biofilter(51%) energy=100
t=17612 A0 deposit critical=biofilter(51%) energy=100
t=17621 A0 process critical=biofilter(51%) energy=100
t=17627 A1 gather critical=biofilter(51%) energy=100
t=17655 A0 deposit critical=biofilter(51%) energy=100
t=17665 A1 gather critical=biofilter(51%) energy=100
t=17904 A1 noop critical=biofilter(50%) energy=90
t=17911 A1 process critical=biofilter(50%) energy=92
t=17946 A1 deposit critical=biofilter(50%) energy=96
t=17950 A0 gather critical=biofilter(50%) energy=100
t=17957 A1 process critical=biofilter(50%) energy=98
t=17969 A0 gather critical=biofilter(50%) energy=99
t=17985 A0 gather critical=biofilter(50%) energy=99
t=17992 A1 deposit critical=biofilter(50%) energy=100
