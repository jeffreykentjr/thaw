## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k1/s16_a1 controller=heuristic condition=heuristic_L0_k1 config=level0_1x arm=k1 K=None jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=404 deposits(bin)=111
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=7452 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=25 B=33 (OBS t=2000) I=100.0
t=3600 20% T=28 P=27 B=30 (OBS t=3500) I=100.0
t=5400 30% T=26 P=39 B=27 (OBS t=5500) I=100.0
t=7200 40% T=45 P=30 B=40 (OBS t=7000) I=100.0
t=9000 50% T=61 P=35 B=36 (OBS t=9000) I=100.0
t=10800 60% T=54 P=30 B=33 (OBS t=11000) I=100.0
t=12600 70% T=48 P=27 B=30 (OBS t=12500) I=100.0
t=14400 80% T=41 P=23 B=27 (OBS t=14500) I=100.0
t=16200 90% T=35 P=20 B=24 (OBS t=16000) I=100.0
t=18000 100% T=28 P=15 B=21 (OBS t=18000) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=480 biofilter first <= 25% (controller critical= readout)
t=1269 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-600 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=600-1445 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1445-2084 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2084-2504 A0.C4 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=2504-2924 A0.C5 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=2924-3344 A0.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3344-3764 A0.C7 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3764-4403 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4403-4823 A0.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=4823-5243 A0.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5243-6088 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=6088-6933 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=6933-7510 A0.C13 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=7510-8325 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=8325-8805 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8805-9297 A0.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9297-9789 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9789-10281 A0.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10281-10773 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10773-11265 A0.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11265-11757 A0.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11757-12249 A0.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12249-12741 A0.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12741-13233 A0.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13233-13725 A0.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13725-14217 A0.C26 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14217-14709 A0.C27 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14709-15201 A0.C28 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15201-15693 A0.C29 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15693-16185 A0.C30 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16185-16677 A0.C31 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16677-17169 A0.C32 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17169-17661 A0.C33 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17661-18000 A0.C34 Z0>Z3 150t | gather x1 Z3(P) | >Z0 ?t
t=0-18000 A0 SUMMARY cycles=34 gathers/trip={1: 26, 3: 1, 4: 7} zone_lanes={'T': 10, 'B/T': 16, 'P': 31} mean_cycle=529t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 57, 'noop': 33, 'process': 56, 'deposit': 56}
t=22-601 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=601-1446 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1446-2085 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2085-2505 A1.C4 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=2505-2925 A1.C5 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=2925-3345 A1.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3345-3765 A1.C7 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=3765-4404 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=4404-4824 A1.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=4824-5244 A1.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5244-6089 A1.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=6089-6934 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=6934-7477 A1.C13 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=7477-8314 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=8314-8804 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8804-9296 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9296-9788 A1.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9788-10280 A1.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10280-10772 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10772-11264 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11264-11756 A1.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11756-12248 A1.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12248-12740 A1.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12740-13232 A1.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13232-13724 A1.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13724-14216 A1.C26 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14216-14708 A1.C27 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14708-15200 A1.C28 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15200-15692 A1.C29 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15692-16184 A1.C30 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16184-16676 A1.C31 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16676-17168 A1.C32 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17168-17660 A1.C33 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17660-18000 A1.C34 Z0>Z3 150t | gather x1 Z3(P) | >Z0 ?t
t=0-18000 A1 SUMMARY cycles=34 gathers/trip={1: 26, 2: 1, 4: 7} zone_lanes={'T': 10, 'B/T': 16, 'P': 30} mean_cycle=529t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 2, 'gather': 56, 'noop': 33, 'process': 55, 'deposit': 55}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17339-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17339 A1 gather critical=power(17%) energy=100
t=17340 A0 gather critical=power(17%) energy=100
t=17583 A1 noop critical=power(16%) energy=92
t=17595 A0 noop critical=power(16%) energy=93
t=17607 A1 process critical=power(16%) energy=95
t=17608 A0 process critical=power(16%) energy=95
t=17638 A1 deposit critical=power(16%) energy=99
t=17639 A0 deposit critical=power(17%) energy=99
t=17831 A1 gather critical=power(16%) energy=100
t=17832 A0 gather critical=power(16%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=62 {'move_to': 2, 'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=52 | per-agent A0:31 A1:31
t=1800-3600 log_steps=44 {'noop': 8, 'process': 14, 'deposit': 14, 'gather': 8} bin_action_starts=38 | per-agent A0:22 A1:22
t=3600-5400 log_steps=48 {'noop': 8, 'process': 14, 'deposit': 14, 'gather': 12} bin_action_starts=40 | per-agent A0:24 A1:24
t=5400-7200 log_steps=57 {'gather': 21, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=47 | per-agent A0:29 A1:28
t=7200-9000 log_steps=48 {'noop': 6, 'process': 15, 'deposit': 15, 'gather': 12} bin_action_starts=39 | per-agent A0:25 A1:23
t=9000-10800 log_steps=30 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 6} bin_action_starts=28 | per-agent A0:15 A1:15
t=10800-12600 log_steps=26 {'gather': 8, 'noop': 6, 'process': 6, 'deposit': 6} bin_action_starts=28 | per-agent A0:13 A1:13
t=12600-14400 log_steps=32 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=30 | per-agent A0:16 A1:16
t=14400-16200 log_steps=30 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 6} bin_action_starts=30 | per-agent A0:15 A1:15
t=16200-18000 log_steps=27 {'gather': 8, 'move_to': 1, 'noop': 6, 'process': 6, 'deposit': 6} bin_action_starts=28 | per-agent A0:13 A1:14
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 5000:1 6000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 10/113

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=2 A1 move_to critical=thermal(20%) energy=100
t=162 A0 gather critical=thermal(19%) energy=100
t=163 A1 gather critical=thermal(19%) energy=100
t=178 A0 gather critical=thermal(19%) energy=99
t=179 A1 gather critical=thermal(19%) energy=99
t=194 A0 gather critical=thermal(19%) energy=98
t=195 A1 gather critical=thermal(19%) energy=98
t=210 A0 gather critical=thermal(19%) energy=97
t=211 A1 gather critical=thermal(19%) energy=97
t=424 A0 noop critical=thermal(18%) energy=91
t=436 A1 noop critical=thermal(18%) energy=92
t=448 A0 process critical=thermal(18%) energy=94
t=449 A1 process critical=thermal(18%) energy=94
t=479 A0 deposit critical=thermal(18%) energy=98
t=480 A1 deposit critical=biofilter(19%) energy=98
t=481 A0 process critical=biofilter(19%) energy=99
t=482 A1 process critical=biofilter(19%) energy=99
t=512 A0 deposit critical=biofilter(19%) energy=100
t=513 A1 deposit critical=biofilter(19%) energy=100
t=514 A0 process critical=biofilter(19%) energy=100
t=515 A1 process critical=biofilter(19%) energy=100
t=545 A0 deposit critical=biofilter(19%) energy=100
t=546 A1 deposit critical=biofilter(19%) energy=100
t=547 A0 process critical=biofilter(19%) energy=100
t=548 A1 process critical=biofilter(19%) energy=100
t=578 A0 deposit critical=biofilter(19%) energy=100
t=579 A1 deposit critical=biofilter(19%) energy=100
t=850 A0 gather critical=biofilter(19%) energy=100
t=851 A1 gather critical=biofilter(19%) energy=100
t=866 A0 gather critical=biofilter(19%) energy=99
t=867 A1 gather critical=biofilter(19%) energy=99
t=882 A0 gather critical=biofilter(18%) energy=99
t=883 A1 gather critical=biofilter(18%) energy=99
t=898 A0 gather critical=biofilter(18%) energy=98
t=899 A1 gather critical=biofilter(18%) energy=98
t=1269 A0 noop critical=power(17%) energy=91
t=1281 A1 noop critical=power(17%) energy=93
t=1293 A0 process critical=power(17%) energy=95
t=1294 A1 process critical=power(17%) energy=95
t=1324 A0 deposit critical=power(17%) energy=99
t=1325 A1 deposit critical=power(17%) energy=99
t=1326 A0 process critical=power(17%) energy=99
t=1327 A1 process critical=power(17%) energy=99
t=1357 A0 deposit critical=power(17%) energy=100
t=1358 A1 deposit critical=power(17%) energy=100
t=1359 A0 process critical=power(17%) energy=100
t=1360 A1 process critical=power(17%) energy=100
t=1390 A0 deposit critical=power(16%) energy=100
t=1391 A1 deposit critical=power(16%) energy=100
t=1392 A0 process critical=power(16%) energy=100
t=1393 A1 process critical=power(16%) energy=100
t=1423 A0 deposit critical=power(16%) energy=100
t=1424 A1 deposit critical=power(16%) energy=100
t=1616 A0 gather critical=power(15%) energy=100
t=1617 A1 gather critical=power(15%) energy=100
t=1632 A0 gather critical=power(15%) energy=100
t=1633 A1 gather critical=power(15%) energy=100
t=1648 A0 gather critical=power(15%) energy=99
t=1649 A1 gather critical=power(15%) energy=99
t=1664 A0 gather critical=power(15%) energy=99
t=1665 A1 gather critical=power(15%) energy=99
t=1908 A0 noop critical=power(13%) energy=91
t=1920 A1 noop critical=power(13%) energy=92
t=1932 A0 process critical=power(13%) energy=94
t=1933 A1 process critical=power(13%) energy=94
t=1963 A0 deposit critical=power(13%) energy=98
t=1964 A1 deposit critical=power(16%) energy=98
t=1965 A0 process critical=power(19%) energy=98
t=1966 A1 process critical=power(19%) energy=98
t=1996 A0 deposit critical=power(19%) energy=100
t=1997 A1 deposit critical=power(22%) energy=100
t=1998 A0 process critical=power(25%) energy=100
t=1999 A1 process critical=power(25%) energy=100
t=2029 A0 deposit critical=power(25%) energy=100
t=2030 A1 deposit critical=thermal(26%) energy=100
t=2031 A0 process critical=thermal(26%) energy=100
t=2032 A1 process critical=thermal(26%) energy=100
t=2062 A0 deposit critical=thermal(26%) energy=100
t=2063 A1 deposit critical=thermal(26%) energy=100
t=2225 A0 gather critical=thermal(26%) energy=100
t=2226 A1 gather critical=thermal(26%) energy=100
t=2427 A0 noop critical=thermal(25%) energy=91
t=2439 A1 noop critical=thermal(25%) energy=93
t=2451 A0 process critical=thermal(25%) energy=95
t=2452 A1 process critical=thermal(25%) energy=95
t=2482 A0 deposit critical=thermal(25%) energy=99
t=2483 A1 deposit critical=thermal(27%) energy=99
t=2645 A0 gather critical=thermal(27%) energy=100
t=2646 A1 gather critical=thermal(27%) energy=100
t=2847 A0 noop critical=thermal(26%) energy=91
t=2859 A1 noop critical=thermal(26%) energy=93
t=2871 A0 process critical=thermal(26%) energy=95
t=2872 A1 process critical=thermal(26%) energy=95
t=2902 A0 deposit critical=thermal(26%) energy=99
t=2903 A1 deposit critical=thermal(27%) energy=99
t=3065 A0 gather critical=thermal(28%) energy=100
t=3066 A1 gather critical=thermal(28%) energy=100
t=3267 A0 noop critical=thermal(27%) energy=91
t=3279 A1 noop critical=thermal(27%) energy=93
t=3291 A0 process critical=thermal(27%) energy=95
t=3292 A1 process critical=thermal(27%) energy=95
t=3322 A0 deposit critical=thermal(27%) energy=99
t=3323 A1 deposit critical=thermal(28%) energy=99
t=3485 A0 gather critical=power(28%) energy=100
t=3486 A1 gather critical=power(28%) energy=100
t=3687 A0 noop critical=power(26%) energy=91
t=3699 A1 noop critical=power(26%) energy=93
t=3711 A0 process critical=power(26%) energy=95
t=3712 A1 process critical=power(26%) energy=95
t=3742 A0 deposit critical=power(26%) energy=99
t=3743 A1 deposit critical=power(26%) energy=99
t=3935 A0 gather critical=power(25%) energy=100
t=3936 A1 gather critical=power(25%) energy=100
t=3951 A0 gather critical=power(25%) energy=100
t=3952 A1 gather critical=power(25%) energy=100
t=3967 A0 gather critical=power(25%) energy=99
t=3968 A1 gather critical=power(25%) energy=99
t=3983 A0 gather critical=power(25%) energy=99
t=3984 A1 gather critical=power(25%) energy=99
t=4227 A0 noop critical=power(23%) energy=91
t=4239 A1 noop critical=power(23%) energy=92
t=4251 A0 process critical=power(23%) energy=94
t=4252 A1 process critical=power(23%) energy=94
t=4282 A0 deposit critical=power(23%) energy=98
t=4283 A1 deposit critical=power(26%) energy=98
t=4284 A0 process critical=thermal(27%) energy=98
t=4285 A1 process critical=thermal(27%) energy=98
t=4315 A0 deposit critical=thermal(27%) energy=100
t=4316 A1 deposit critical=thermal(27%) energy=100
t=4317 A0 process critical=thermal(27%) energy=100
t=4318 A1 process critical=thermal(27%) energy=100
t=4348 A0 deposit critical=thermal(27%) energy=100
t=4349 A1 deposit critical=thermal(27%) energy=100
t=4350 A0 process critical=thermal(27%) energy=100
t=4351 A1 process critical=thermal(27%) energy=100
t=4381 A0 deposit critical=thermal(27%) energy=100
t=4382 A1 deposit critical=thermal(27%) energy=100
t=4544 A0 gather critical=thermal(26%) energy=100
t=4545 A1 gather critical=thermal(26%) energy=100
t=4746 A0 noop critical=thermal(25%) energy=91
t=4758 A1 noop critical=thermal(25%) energy=93
t=4770 A0 process critical=thermal(25%) energy=95
t=4771 A1 process critical=thermal(25%) energy=95
t=4801 A0 deposit critical=thermal(25%) energy=99
t=4802 A1 deposit critical=thermal(26%) energy=99
t=4964 A0 gather critical=thermal(26%) energy=100
t=4965 A1 gather critical=thermal(26%) energy=100
t=5166 A0 noop critical=thermal(26%) energy=91
t=5178 A1 noop critical=thermal(26%) energy=93
t=5190 A0 process critical=thermal(26%) energy=95
t=5191 A1 process critical=thermal(26%) energy=95
t=5221 A0 deposit critical=thermal(25%) energy=99
t=5222 A1 deposit critical=thermal(26%) energy=99
t=5493 A0 gather critical=thermal(26%) energy=100
t=5494 A1 gather critical=thermal(26%) energy=100
t=5509 A0 gather critical=thermal(26%) energy=99
t=5510 A1 gather critical=thermal(26%) energy=99
t=5525 A0 gather critical=thermal(26%) energy=99
t=5526 A1 gather critical=thermal(26%) energy=99
t=5541 A0 gather critical=thermal(26%) energy=98
t=5542 A1 gather critical=thermal(26%) energy=98
t=5912 A0 noop critical=thermal(25%) energy=91
t=5924 A1 noop critical=thermal(25%) energy=92
t=5936 A0 process critical=thermal(25%) energy=94
t=5937 A1 process critical=thermal(25%) energy=94
t=5967 A0 deposit critical=thermal(25%) energy=98
t=5968 A1 deposit critical=biofilter(26%) energy=98
t=5969 A0 process critical=biofilter(26%) energy=98
t=5970 A1 process critical=biofilter(26%) energy=98
t=6000 A0 deposit critical=biofilter(26%) energy=100
t=6001 A1 deposit critical=biofilter(26%) energy=100
t=6002 A0 process critical=biofilter(26%) energy=100
t=6003 A1 process critical=biofilter(26%) energy=100
t=6033 A0 deposit critical=biofilter(26%) energy=100
t=6034 A1 deposit critical=biofilter(26%) energy=100
t=6035 A0 process critical=biofilter(26%) energy=100
t=6036 A1 process critical=biofilter(26%) energy=100
t=6066 A0 deposit critical=biofilter(26%) energy=100
t=6067 A1 deposit critical=biofilter(26%) energy=100
t=6338 A0 gather critical=biofilter(25%) energy=100
t=6339 A1 gather critical=biofilter(25%) energy=100
t=6354 A0 gather critical=biofilter(25%) energy=99
t=6355 A1 gather critical=biofilter(25%) energy=99
t=6370 A0 gather critical=biofilter(25%) energy=99
t=6371 A1 gather critical=biofilter(25%) energy=99
t=6386 A0 gather critical=biofilter(25%) energy=98
t=6387 A1 gather critical=biofilter(25%) energy=98
t=6757 A0 noop critical=biofilter(24%) energy=91
t=6769 A1 noop critical=biofilter(24%) energy=93
t=6781 A0 process critical=biofilter(24%) energy=95
t=6782 A1 process critical=biofilter(24%) energy=95
t=6812 A0 deposit critical=biofilter(24%) energy=99
t=6813 A1 deposit critical=biofilter(26%) energy=99
t=6814 A0 process critical=biofilter(28%) energy=99
t=6815 A1 process critical=biofilter(28%) energy=99
t=6845 A0 deposit critical=biofilter(28%) energy=100
t=6846 A1 deposit critical=biofilter(30%) energy=100
t=6847 A0 process critical=power(31%) energy=100
t=6848 A1 process critical=power(31%) energy=100
t=6878 A0 deposit critical=power(31%) energy=100
t=6879 A1 deposit critical=power(31%) energy=100
t=6880 A0 process critical=power(31%) energy=100
t=6881 A1 process critical=power(31%) energy=100
t=6911 A0 deposit critical=power(31%) energy=100
t=6912 A1 deposit critical=power(30%) energy=100
t=7104 A0 gather critical=power(29%) energy=100
t=7105 A1 gather critical=power(29%) energy=100
t=7120 A0 gather critical=power(29%) energy=100
t=7121 A1 gather critical=power(29%) energy=100
t=7136 A0 gather critical=power(29%) energy=99
t=7367 A1 noop critical=power(28%) energy=92
t=7379 A0 noop critical=power(28%) energy=91
t=7391 A1 process critical=power(28%) energy=95
t=7392 A0 process critical=power(28%) energy=93
t=7422 A1 deposit critical=power(27%) energy=99
t=7423 A0 deposit critical=power(30%) energy=97
t=7424 A1 process critical=power(33%) energy=99
t=7425 A0 process critical=power(33%) energy=97
t=7455 A1 deposit critical=power(33%) energy=100
t=7456 A0 deposit critical=power(36%) energy=100
t=7458 A0 process critical=power(39%) energy=100
t=7489 A0 deposit critical=power(39%) energy=100
t=7727 A1 gather critical=power(38%) energy=100
t=7743 A1 gather critical=power(38%) energy=99
t=7759 A1 gather critical=power(38%) energy=99
t=7760 A0 gather critical=power(38%) energy=100
t=7775 A1 gather critical=power(38%) energy=98
t=7776 A0 gather critical=power(38%) energy=99
t=7792 A0 gather critical=power(38%) energy=99
t=7808 A0 gather critical=power(38%) energy=98
t=8154 A1 noop critical=power(36%) energy=92
t=8166 A1 process critical=power(36%) energy=93
t=8176 A0 noop critical=power(36%) energy=90
t=8177 A0 process critical=power(36%) energy=90
t=8197 A1 deposit critical=power(36%) energy=98
t=8198 A1 process critical=power(36%) energy=98
t=8208 A0 deposit critical=power(36%) energy=94
t=8209 A0 process critical=power(36%) energy=94
t=8229 A1 deposit critical=power(35%) energy=100
t=8230 A1 process critical=power(35%) energy=100
t=8240 A0 deposit critical=power(35%) energy=99
t=8241 A0 process critical=power(35%) energy=99
t=8261 A1 deposit critical=power(35%) energy=100
t=8262 A1 process critical=power(35%) energy=100
t=8272 A0 deposit critical=power(35%) energy=100
t=8273 A0 process critical=power(35%) energy=100
t=8293 A1 deposit critical=power(35%) energy=100
t=8304 A0 deposit critical=power(35%) energy=100
t=8485 A1 gather critical=power(34%) energy=100
t=8496 A0 gather critical=power(34%) energy=100
t=8727 A1 noop critical=power(32%) energy=91
t=8739 A0 noop critical=power(32%) energy=91
t=8751 A1 process critical=power(32%) energy=95
t=8752 A0 process critical=power(32%) energy=93
t=8782 A1 deposit critical=power(32%) energy=99
t=8783 A0 deposit critical=power(35%) energy=97
t=8975 A1 gather critical=power(35%) energy=100
t=8976 A0 gather critical=power(35%) energy=100
t=9219 A1 noop critical=power(33%) energy=92
t=9231 A0 noop critical=power(33%) energy=93
t=9243 A1 process critical=power(33%) energy=95
t=9244 A0 process critical=power(33%) energy=95
t=9274 A1 deposit critical=power(33%) energy=99
t=9275 A0 deposit critical=power(34%) energy=99
t=9467 A1 gather critical=power(34%) energy=100
t=9468 A0 gather critical=power(34%) energy=100
t=9711 A1 noop critical=power(32%) energy=92
t=9723 A0 noop critical=power(32%) energy=93
t=9735 A1 process critical=power(32%) energy=95
t=9736 A0 process critical=power(32%) energy=95
t=9766 A1 deposit critical=power(32%) energy=99
t=9767 A0 deposit critical=power(33%) energy=99
t=9959 A1 gather critical=power(33%) energy=100
t=9960 A0 gather critical=power(33%) energy=100
t=10203 A1 noop critical=power(31%) energy=92
t=10215 A0 noop critical=power(31%) energy=93
t=10227 A1 process critical=power(31%) energy=95
t=10228 A0 process critical=power(31%) energy=95
t=10258 A1 deposit critical=power(31%) energy=99
t=10259 A0 deposit critical=power(32%) energy=99
t=10451 A1 gather critical=power(32%) energy=100
t=10452 A0 gather critical=power(32%) energy=100
t=10695 A1 noop critical=power(30%) energy=92
t=10707 A0 noop critical=power(30%) energy=93
t=10719 A1 process critical=power(30%) energy=95
t=10720 A0 process critical=power(30%) energy=95
t=10750 A1 deposit critical=power(30%) energy=99
t=10751 A0 deposit critical=power(31%) energy=99
t=10943 A1 gather critical=power(31%) energy=100
t=10944 A0 gather critical=power(31%) energy=100
t=11187 A1 noop critical=power(29%) energy=92
t=11199 A0 noop critical=power(29%) energy=93
t=11211 A1 process critical=power(29%) energy=95
t=11212 A0 process critical=power(29%) energy=95
t=11242 A1 deposit critical=power(29%) energy=99
t=11243 A0 deposit critical=power(30%) energy=99
t=11435 A1 gather critical=power(30%) energy=100
t=11436 A0 gather critical=power(30%) energy=100
t=11679 A1 noop critical=power(28%) energy=92
t=11691 A0 noop critical=power(28%) energy=93
t=11703 A1 process critical=power(28%) energy=95
t=11704 A0 process critical=power(28%) energy=95
t=11734 A1 deposit critical=power(28%) energy=99
t=11735 A0 deposit critical=power(29%) energy=99
t=11927 A1 gather critical=power(29%) energy=100
t=11928 A0 gather critical=power(29%) energy=100
t=12171 A1 noop critical=power(27%) energy=92
t=12183 A0 noop critical=power(27%) energy=93
t=12195 A1 process critical=power(27%) energy=95
t=12196 A0 process critical=power(27%) energy=95
t=12226 A1 deposit critical=power(27%) energy=99
t=12227 A0 deposit critical=power(28%) energy=99
t=12419 A1 gather critical=power(28%) energy=100
t=12420 A0 gather critical=power(28%) energy=100
t=12663 A1 noop critical=power(26%) energy=92
t=12675 A0 noop critical=power(26%) energy=93
t=12687 A1 process critical=power(26%) energy=95
t=12688 A0 process critical=power(26%) energy=95
t=12718 A1 deposit critical=power(26%) energy=99
t=12719 A0 deposit critical=power(27%) energy=99
t=12911 A1 gather critical=power(27%) energy=100
t=12912 A0 gather critical=power(27%) energy=100
t=13155 A1 noop critical=power(25%) energy=92
t=13167 A0 noop critical=power(25%) energy=93
t=13179 A1 process critical=power(25%) energy=95
t=13180 A0 process critical=power(25%) energy=95
t=13210 A1 deposit critical=power(25%) energy=99
t=13211 A0 deposit critical=power(26%) energy=99
t=13403 A1 gather critical=power(26%) energy=100
t=13404 A0 gather critical=power(26%) energy=100
t=13647 A1 noop critical=power(24%) energy=92
t=13659 A0 noop critical=power(24%) energy=93
t=13671 A1 process critical=power(24%) energy=95
t=13672 A0 process critical=power(24%) energy=95
t=13702 A1 deposit critical=power(24%) energy=99
t=13703 A0 deposit critical=power(25%) energy=99
t=13895 A1 gather critical=power(25%) energy=100
t=13896 A0 gather critical=power(25%) energy=100
t=14139 A1 noop critical=power(23%) energy=92
t=14151 A0 noop critical=power(23%) energy=93
t=14163 A1 process critical=power(23%) energy=95
t=14164 A0 process critical=power(23%) energy=95
t=14194 A1 deposit critical=power(23%) energy=99
t=14195 A0 deposit critical=power(24%) energy=99
t=14387 A1 gather critical=power(24%) energy=100
t=14388 A0 gather critical=power(24%) energy=100
t=14631 A1 noop critical=power(22%) energy=92
t=14643 A0 noop critical=power(22%) energy=93
t=14655 A1 process critical=power(22%) energy=95
t=14656 A0 process critical=power(22%) energy=95
t=14686 A1 deposit critical=power(22%) energy=99
t=14687 A0 deposit critical=power(23%) energy=99
t=14879 A1 gather critical=power(23%) energy=100
t=14880 A0 gather critical=power(22%) energy=100
t=15123 A1 noop critical=power(21%) energy=92
t=15135 A0 noop critical=power(21%) energy=93
t=15147 A1 process critical=power(21%) energy=95
t=15148 A0 process critical=power(21%) energy=95
t=15178 A1 deposit critical=power(21%) energy=99
t=15179 A0 deposit critical=power(22%) energy=99
t=15371 A1 gather critical=power(21%) energy=100
t=15372 A0 gather critical=power(21%) energy=100
t=15615 A1 noop critical=power(20%) energy=92
t=15627 A0 noop critical=power(20%) energy=93
t=15639 A1 process critical=power(20%) energy=95
t=15640 A0 process critical=power(20%) energy=95
t=15670 A1 deposit critical=power(20%) energy=99
t=15671 A0 deposit critical=power(21%) energy=99
t=15863 A1 gather critical=power(20%) energy=100
t=15864 A0 gather critical=power(20%) energy=100
t=16107 A1 noop critical=power(19%) energy=92
t=16119 A0 noop critical=power(19%) energy=93
t=16131 A1 process critical=power(19%) energy=95
t=16132 A0 process critical=power(19%) energy=95
t=16162 A1 deposit critical=power(19%) energy=99
t=16163 A0 deposit critical=power(20%) energy=99
t=16355 A1 gather critical=power(19%) energy=100
t=16356 A0 gather critical=power(19%) energy=100
t=16371 A1 move_to critical=power(19%) energy=100
t=16599 A1 noop critical=power(18%) energy=92
t=16611 A0 noop critical=power(18%) energy=93
t=16623 A1 process critical=power(18%) energy=95
t=16624 A0 process critical=power(18%) energy=95
t=16654 A1 deposit critical=power(18%) energy=99
t=16655 A0 deposit critical=power(19%) energy=99
t=16847 A1 gather critical=power(18%) energy=100
t=16848 A0 gather critical=power(18%) energy=100
t=17091 A1 noop critical=power(17%) energy=92
t=17103 A0 noop critical=power(17%) energy=93
t=17115 A1 process critical=power(17%) energy=95
t=17116 A0 process critical=power(17%) energy=95
t=17146 A1 deposit critical=power(17%) energy=99
t=17147 A0 deposit critical=power(18%) energy=99
t=17339 A1 gather critical=power(17%) energy=100
t=17340 A0 gather critical=power(17%) energy=100
t=17583 A1 noop critical=power(16%) energy=92
t=17595 A0 noop critical=power(16%) energy=93
t=17607 A1 process critical=power(16%) energy=95
t=17608 A0 process critical=power(16%) energy=95
t=17638 A1 deposit critical=power(16%) energy=99
t=17639 A0 deposit critical=power(17%) energy=99
t=17831 A1 gather critical=power(16%) energy=100
t=17832 A0 gather critical=power(16%) energy=100
