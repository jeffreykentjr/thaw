## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k12/s16_a1 controller=heuristic condition=heuristic_E133B50_k12 config=econ_m133_b50_1x arm=k12 K=12 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=27.64 cv=1.69 dispatches=652 log_steps=564 deposits(bin)=172
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9276 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2000) I=100.0
t=3600 20% T=40 P=20 B=26 (OBS t=3502) I=100.0
t=5400 30% T=30 P=28 B=39 (OBS t=5509) I=100.0
t=7200 40% T=33 P=29 B=36 (OBS t=7004) I=100.0
t=9000 50% T=31 P=28 B=31 (OBS t=9008) I=100.0
t=10800 60% T=49 P=21 B=27 (OBS t=11000) I=100.0
t=12600 70% T=41 P=26 B=23 (OBS t=12521) I=100.0
t=14400 80% T=31 P=20 B=34 (OBS t=14503) I=100.0
t=16200 90% T=24 P=23 B=30 (OBS t=16008) I=100.0
t=18000 100% T=24 P=22 B=26 (OBS t=18011) I=100.0
t=1503 power first <= 25% (controller critical= readout)
t=3241 biofilter first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-725 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 50t in 2 spans
t=725-1691 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 31t in 1 spans
t=1691-2498 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 69t in 2 spans
t=2498-3510 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 63t in 2 spans
t=3510-4278 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 60t in 2 spans
t=4278-5271 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 60t in 2 spans
t=5271-6053 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 60t in 2 spans
t=6053-6804 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 140t in 4 spans
t=6804-7564 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 74t in 2 spans
t=7564-8283 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 90t in 3 spans
t=8283-9101 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 94t in 3 spans
t=9101-9895 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 58t in 2 spans
t=9895-10889 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 110t in 3 spans
t=10889-11571 A0.C14 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 57t in 2 spans
t=11571-12350 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 33t in 1 spans
t=12350-13340 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 103t in 3 spans
t=13340-14146 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 107t in 3 spans
t=14146-14716 A0.C18 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=14716-15488 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 27t in 1 spans
t=15488-16196 A0.C20 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 28t in 1 spans
t=16196-16926 A0.C21 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 56t in 2 spans
t=16926-17768 A0.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 109t in 3 spans
t=17768-18001 A0.C23 Z0>Z3 150t | gather x2 Z3(P)x2
t=0-18000 A0 SUMMARY cycles=23 gathers/trip={2: 2, 3: 2, 4: 19} zone_lanes={'T': 16, 'B/T': 20, 'P': 50} mean_cycle=782t idle=1479t (8.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 86, 'noop': 22, 'process': 84, 'deposit': 84}
t=29-750 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 58t in 2 spans
t=750-1718 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 88t in 3 spans
t=1718-2521 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 124t in 4 spans
t=2521-3539 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 120t in 4 spans
t=3539-4316 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 80t in 3 spans
t=4316-5316 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 72t in 2 spans
t=5316-6087 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 69t in 2 spans
t=6087-6816 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 119t in 4 spans
t=6816-7587 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 82t in 3 spans
t=7587-8311 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 96t in 3 spans
t=8311-9129 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 134t in 4 spans
t=9129-9850 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 88t in 2 spans
t=9850-10849 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 70t in 2 spans
t=10849-11605 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 69t in 2 spans
t=11605-12427 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 71t in 2 spans
t=12427-13445 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 114t in 3 spans
t=13445-14209 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 83t in 2 spans
t=14209-14974 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 67t in 2 spans
t=14974-15754 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 92t in 3 spans
t=15754-16540 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 69t in 2 spans
t=16540-17254 A1.C21 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 51t in 2 spans
t=17254-17991 A1.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 36t in 1 spans
t=17991-18001 A1.C23 Z0>? ?t | ABORTED no gather
t=0-18000 A1 SUMMARY cycles=23 gathers/trip={0: 1, 4: 22} zone_lanes={'T': 20, 'B/T': 20, 'P': 48} mean_cycle=781t idle=1852t (10.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 88, 'noop': 22, 'process': 88, 'deposit': 88}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18001 E.2 end of metrics log outcome=win
t=17766-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17766 A1 process critical=power(41%) energy=91
t=17806 A1 deposit critical=power(40%) energy=96
t=17811 A1 process critical=power(42%) energy=97
t=17853 A1 deposit critical=power(41%) energy=100
t=17860 A1 process critical=power(43%) energy=100
t=17903 A1 deposit critical=power(42%) energy=100
t=17905 A1 process critical=power(44%) energy=100
t=17949 A1 deposit critical=power(44%) energy=100
t=17965 A0 gather critical=power(45%) energy=100
t=17993 A0 gather critical=power(45%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=60 {'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=7200-9000 log_steps=63 {'noop': 6, 'process': 21, 'deposit': 20, 'gather': 16} bin_action_starts=45 | per-agent A0:32 A1:31
t=9000-10800 log_steps=56 {'process': 18, 'deposit': 18, 'gather': 16, 'noop': 4} bin_action_starts=42 | per-agent A0:27 A1:29
t=10800-12600 log_steps=52 {'process': 16, 'deposit': 17, 'gather': 15, 'noop': 4} bin_action_starts=41 | per-agent A0:25 A1:27
t=12600-14400 log_steps=55 {'gather': 19, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=44 | per-agent A0:28 A1:27
t=14400-16200 log_steps=57 {'gather': 18, 'noop': 5, 'process': 17, 'deposit': 17} bin_action_starts=45 | per-agent A0:28 A1:29
t=16200-18000 log_steps=63 {'noop': 5, 'process': 20, 'deposit': 20, 'gather': 18} bin_action_starts=47 | per-agent A0:28 A1:35
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:1 5000:2 6000:1 7000:1 8000:1 9000:4 12000:1 13000:1 16000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 20/174

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=9 A1 move_to critical=thermal(40%) energy=100
t=168 A0 gather critical=thermal(38%) energy=100
t=175 A1 gather critical=thermal(38%) energy=100
t=191 A0 gather critical=thermal(38%) energy=99
t=192 A1 gather critical=thermal(38%) energy=99
t=229 A0 gather critical=thermal(38%) energy=98
t=244 A1 gather critical=thermal(38%) energy=98
t=248 A0 gather critical=thermal(38%) energy=97
t=267 A1 gather critical=thermal(37%) energy=97
t=479 A0 noop critical=thermal(35%) energy=91
t=494 A1 noop critical=thermal(35%) energy=92
t=504 A0 process critical=thermal(35%) energy=95
t=522 A1 process critical=thermal(35%) energy=96
t=543 A0 deposit critical=thermal(35%) energy=100
t=559 A0 process critical=biofilter(37%) energy=100
t=571 A1 deposit critical=biofilter(37%) energy=100
t=582 A1 process critical=biofilter(37%) energy=100
t=598 A0 deposit critical=biofilter(37%) energy=100
t=604 A0 process critical=biofilter(37%) energy=100
t=622 A1 deposit critical=biofilter(37%) energy=100
t=631 A1 process critical=biofilter(37%) energy=100
t=645 A0 deposit critical=biofilter(37%) energy=100
t=651 A0 process critical=biofilter(37%) energy=100
t=665 A1 deposit critical=biofilter(37%) energy=100
t=680 A1 process critical=biofilter(37%) energy=100
t=692 A0 deposit critical=biofilter(37%) energy=100
t=723 A1 deposit critical=biofilter(37%) energy=100
t=982 A0 gather critical=power(34%) energy=100
t=1002 A1 gather critical=power(34%) energy=100
t=1015 A0 gather critical=power(33%) energy=99
t=1026 A1 gather critical=power(33%) energy=99
t=1041 A0 gather critical=power(33%) energy=99
t=1055 A1 gather critical=power(33%) energy=99
t=1066 A0 gather critical=power(33%) energy=98
t=1079 A1 gather critical=power(32%) energy=98
t=1439 A0 noop critical=power(26%) energy=91
t=1453 A1 noop critical=power(26%) energy=91
t=1470 A0 process critical=power(26%) energy=95
t=1482 A1 process critical=power(26%) energy=95
t=1503 A0 deposit critical=power(25%) energy=100
t=1516 A0 process critical=power(25%) energy=100
t=1521 A1 deposit critical=power(25%) energy=100
t=1533 A1 process critical=power(25%) energy=100
t=1552 A0 deposit critical=power(25%) energy=100
t=1568 A0 process critical=power(24%) energy=100
t=1575 A1 deposit critical=power(24%) energy=100
t=1579 A1 process critical=power(24%) energy=100
t=1606 A0 deposit critical=power(24%) energy=100
t=1621 A0 process critical=power(23%) energy=100
t=1624 A1 deposit critical=power(23%) energy=100
t=1641 A1 process critical=power(23%) energy=100
t=1655 A0 deposit critical=power(23%) energy=100
t=1691 A1 deposit critical=power(22%) energy=100
t=1877 A0 gather critical=power(19%) energy=100
t=1900 A1 gather critical=power(19%) energy=100
t=1919 A0 gather critical=power(19%) energy=100
t=1938 A1 gather critical=power(18%) energy=100
t=1940 A0 gather critical=power(18%) energy=99
t=1964 A1 gather critical=power(18%) energy=99
t=1965 A0 gather critical=power(18%) energy=99
t=1980 A1 gather critical=power(18%) energy=99
t=2223 A0 noop critical=power(14%) energy=91
t=2235 A1 noop critical=power(13%) energy=92
t=2244 A0 process critical=power(13%) energy=94
t=2260 A1 process critical=power(13%) energy=95
t=2285 A0 deposit critical=power(13%) energy=99
t=2303 A0 process critical=power(18%) energy=100
t=2316 A1 deposit critical=power(18%) energy=100
t=2330 A1 process critical=power(24%) energy=100
t=2343 A0 deposit critical=power(24%) energy=100
t=2356 A0 process critical=biofilter(29%) energy=100
t=2373 A1 deposit critical=biofilter(29%) energy=100
t=2392 A1 process critical=biofilter(29%) energy=100
t=2406 A0 deposit critical=biofilter(29%) energy=100
t=2408 A0 process critical=biofilter(29%) energy=100
t=2428 A1 deposit critical=biofilter(29%) energy=100
t=2449 A1 process critical=biofilter(29%) energy=100
t=2469 A0 deposit critical=biofilter(29%) energy=100
t=2492 A1 deposit critical=biofilter(29%) energy=100
t=2752 A0 gather critical=biofilter(27%) energy=100
t=2779 A1 gather critical=biofilter(27%) energy=100
t=2797 A0 gather critical=biofilter(27%) energy=99
t=2811 A1 gather critical=biofilter(27%) energy=99
t=2827 A0 gather critical=biofilter(27%) energy=99
t=2834 A1 gather critical=biofilter(27%) energy=99
t=2849 A0 gather critical=biofilter(27%) energy=98
t=2860 A1 gather critical=biofilter(27%) energy=98
t=3241 A0 noop critical=biofilter(25%) energy=93
t=3258 A1 noop critical=biofilter(25%) energy=94
t=3274 A0 process critical=biofilter(25%) energy=98
t=3283 A1 process critical=biofilter(25%) energy=97
t=3312 A0 deposit critical=biofilter(25%) energy=100
t=3334 A0 process critical=biofilter(29%) energy=100
t=3343 A1 deposit critical=biofilter(29%) energy=100
t=3358 A1 process critical=biofilter(33%) energy=100
t=3370 A0 deposit critical=biofilter(32%) energy=100
t=3387 A0 process critical=biofilter(36%) energy=100
t=3395 A1 deposit critical=biofilter(36%) energy=100
t=3413 A1 process critical=biofilter(40%) energy=100
t=3423 A0 deposit critical=biofilter(40%) energy=100
t=3437 A0 process critical=power(42%) energy=100
t=3445 A1 deposit critical=power(42%) energy=100
t=3464 A1 process critical=power(41%) energy=100
t=3474 A0 deposit critical=power(41%) energy=100
t=3502 A1 deposit critical=power(41%) energy=100
t=3685 A0 gather critical=power(38%) energy=100
t=3711 A0 gather critical=power(37%) energy=100
t=3719 A1 gather critical=power(37%) energy=100
t=3734 A0 gather critical=power(37%) energy=99
t=3755 A1 gather critical=power(36%) energy=100
t=3769 A0 gather critical=power(36%) energy=99
t=3782 A1 gather critical=power(36%) energy=99
t=3807 A1 gather critical=power(36%) energy=99
t=4023 A0 noop critical=power(32%) energy=91
t=4039 A0 process critical=power(32%) energy=93
t=4062 A1 noop critical=power(31%) energy=92
t=4077 A1 process critical=power(31%) energy=94
t=4088 A0 deposit critical=power(31%) energy=100
t=4094 A0 process critical=power(37%) energy=100
t=4119 A1 deposit critical=power(36%) energy=99
t=4126 A1 process critical=power(42%) energy=100
t=4136 A0 deposit critical=power(42%) energy=100
t=4146 A0 process critical=power(48%) energy=100
t=4157 A1 deposit critical=power(48%) energy=100
t=4183 A1 process critical=biofilter(53%) energy=100
t=4206 A0 deposit critical=biofilter(53%) energy=100
t=4211 A0 process critical=biofilter(53%) energy=100
t=4218 A1 deposit critical=biofilter(53%) energy=100
t=4239 A1 process critical=biofilter(52%) energy=100
t=4252 A0 deposit critical=biofilter(52%) energy=100
t=4285 A1 deposit critical=biofilter(52%) energy=100
t=4534 A0 gather critical=biofilter(51%) energy=100
t=4562 A0 gather critical=biofilter(51%) energy=99
t=4568 A1 gather critical=biofilter(51%) energy=100
t=4585 A0 gather critical=biofilter(51%) energy=99
t=4603 A1 gather critical=biofilter(51%) energy=99
t=4629 A0 gather critical=biofilter(51%) energy=98
t=4642 A1 gather critical=biofilter(51%) energy=99
t=4666 A1 gather critical=biofilter(51%) energy=98
t=5015 A0 noop critical=biofilter(49%) energy=91
t=5038 A0 process critical=biofilter(49%) energy=94
t=5052 A1 noop critical=biofilter(49%) energy=91
t=5066 A1 process critical=biofilter(49%) energy=93
t=5086 A0 deposit critical=biofilter(49%) energy=100
t=5101 A0 process critical=biofilter(53%) energy=100
t=5113 A1 deposit critical=biofilter(52%) energy=99
t=5130 A1 process critical=biofilter(56%) energy=100
t=5132 A0 deposit critical=biofilter(56%) energy=100
t=5143 A0 process critical=biofilter(60%) energy=100
t=5169 A1 deposit critical=biofilter(60%) energy=100
t=5180 A1 process critical=power(61%) energy=100
t=5193 A0 deposit critical=power(61%) energy=100
t=5200 A0 process critical=power(61%) energy=100
t=5219 A1 deposit critical=power(60%) energy=100
t=5228 A1 process critical=power(60%) energy=100
t=5245 A0 deposit critical=power(60%) energy=100
t=5279 A1 deposit critical=power(59%) energy=100
t=5452 A0 gather critical=power(57%) energy=100
t=5480 A0 gather critical=power(56%) energy=100
t=5498 A1 gather critical=power(56%) energy=100
t=5509 A0 gather critical=power(56%) energy=99
t=5524 A1 gather critical=power(55%) energy=100
t=5546 A0 gather critical=power(55%) energy=99
t=5555 A1 gather critical=power(55%) energy=99
t=5575 A1 gather critical=power(55%) energy=99
t=5810 A0 noop critical=power(51%) energy=92
t=5816 A0 process critical=power(51%) energy=93
t=5824 A1 noop critical=power(50%) energy=91
t=5836 A1 process critical=power(50%) energy=93
t=5853 A0 deposit critical=power(50%) energy=98
t=5864 A0 process critical=power(56%) energy=100
t=5871 A1 deposit critical=power(56%) energy=97
t=5888 A1 process critical=thermal(57%) energy=100
t=5904 A0 deposit critical=thermal(57%) energy=100
t=5913 A0 process critical=thermal(57%) energy=100
t=5925 A1 deposit critical=thermal(57%) energy=100
t=5938 A1 process critical=thermal(57%) energy=100
t=5964 A0 deposit critical=thermal(56%) energy=100
t=5978 A0 process critical=thermal(56%) energy=100
t=5984 A1 deposit critical=thermal(56%) energy=100
t=5996 A1 process critical=thermal(56%) energy=100
t=6014 A0 deposit critical=thermal(56%) energy=100
t=6052 A1 deposit critical=thermal(55%) energy=100
t=6205 A0 gather critical=thermal(54%) energy=100
t=6233 A1 gather critical=thermal(54%) energy=100
t=6251 A0 gather critical=thermal(53%) energy=99
t=6258 A1 gather critical=thermal(53%) energy=99
t=6270 A0 gather critical=thermal(53%) energy=98
t=6276 A1 gather critical=thermal(53%) energy=98
t=6287 A0 gather critical=thermal(53%) energy=97
t=6305 A1 gather critical=thermal(53%) energy=97
t=6516 A0 noop critical=thermal(51%) energy=91
t=6535 A1 noop critical=thermal(51%) energy=93
t=6558 A0 process critical=thermal(50%) energy=97
t=6566 A1 process critical=thermal(50%) energy=97
t=6589 A0 deposit critical=thermal(50%) energy=100
t=6596 A0 process critical=thermal(54%) energy=100
t=6615 A1 deposit critical=thermal(54%) energy=100
t=6633 A1 process critical=thermal(58%) energy=100
t=6651 A0 deposit critical=thermal(57%) energy=100
t=6658 A0 process critical=thermal(59%) energy=100
t=6675 A1 deposit critical=thermal(59%) energy=100
t=6689 A1 process critical=thermal(61%) energy=100
t=6697 A0 deposit critical=thermal(61%) energy=100
t=6713 A0 process critical=power(62%) energy=100
t=6735 A1 deposit critical=power(62%) energy=100
t=6744 A1 process critical=power(61%) energy=100
t=6769 A0 deposit critical=power(61%) energy=100
t=6795 A1 deposit critical=power(61%) energy=100
t=6976 A0 gather critical=power(58%) energy=100
t=6993 A1 gather critical=power(57%) energy=100
t=7004 A0 gather critical=power(57%) energy=100
t=7014 A1 gather critical=power(57%) energy=100
t=7025 A0 gather critical=power(57%) energy=99
t=7044 A1 gather critical=power(56%) energy=99
t=7055 A0 gather critical=power(56%) energy=99
t=7068 A1 gather critical=power(56%) energy=99
t=7318 A0 noop critical=power(52%) energy=92
t=7320 A1 noop critical=power(52%) energy=91
t=7332 A0 process critical=power(52%) energy=94
t=7341 A1 process critical=power(52%) energy=94
t=7363 A0 deposit critical=power(51%) energy=98
t=7372 A0 process critical=power(57%) energy=100
t=7387 A1 deposit critical=power(57%) energy=100
t=7402 A1 process critical=power(59%) energy=100
t=7405 A0 deposit critical=power(59%) energy=100
t=7410 A0 process critical=power(60%) energy=100
t=7436 A1 deposit critical=power(60%) energy=100
t=7457 A1 process critical=thermal(61%) energy=100
t=7465 A0 deposit critical=thermal(61%) energy=100
t=7471 A0 process critical=thermal(61%) energy=100
t=7500 A1 deposit critical=thermal(61%) energy=100
t=7513 A1 process critical=thermal(61%) energy=100
t=7541 A0 deposit critical=thermal(61%) energy=100
t=7552 A1 deposit critical=thermal(60%) energy=100
t=7705 A0 gather critical=thermal(59%) energy=100
t=7725 A0 gather critical=thermal(59%) energy=99
t=7739 A1 gather critical=thermal(59%) energy=100
t=7749 A0 gather critical=thermal(59%) energy=98
t=7760 A1 gather critical=thermal(58%) energy=99
t=7784 A0 gather critical=thermal(58%) energy=97
t=7797 A1 gather critical=thermal(58%) energy=98
t=7818 A1 gather critical=thermal(58%) energy=97
t=8017 A0 noop critical=thermal(56%) energy=93
t=8031 A0 process critical=thermal(56%) energy=95
t=8043 A1 noop critical=thermal(56%) energy=91
t=8054 A1 process critical=thermal(55%) energy=93
t=8077 A0 deposit critical=thermal(55%) energy=100
t=8086 A0 process critical=thermal(57%) energy=100
t=8110 A1 deposit critical=thermal(57%) energy=100
t=8123 A1 process critical=thermal(59%) energy=100
t=8139 A0 deposit critical=power(59%) energy=100
t=8151 A0 process critical=power(58%) energy=100
t=8168 A1 deposit critical=power(58%) energy=100
t=8185 A1 process critical=power(58%) energy=100
t=8195 A0 deposit critical=power(58%) energy=100
t=8203 A0 process critical=power(57%) energy=100
t=8227 A1 deposit critical=power(57%) energy=100
t=8240 A1 process critical=power(57%) energy=100
t=8252 A0 deposit critical=power(57%) energy=100
t=8274 A1 deposit critical=power(56%) energy=100
t=8465 A0 gather critical=power(53%) energy=100
t=8505 A1 gather critical=power(53%) energy=100
t=8516 A0 gather critical=power(52%) energy=100
t=8524 A1 gather critical=power(52%) energy=100
t=8542 A0 gather critical=power(52%) energy=99
t=8550 A1 gather critical=power(52%) energy=99
t=8571 A0 gather critical=power(51%) energy=99
t=8577 A1 gather critical=power(51%) energy=99
t=8826 A0 noop critical=power(47%) energy=91
t=8843 A1 noop critical=power(47%) energy=91
t=8851 A0 process critical=power(47%) energy=95
t=8875 A1 process critical=power(46%) energy=96
t=8891 A0 deposit critical=power(46%) energy=100
t=8905 A0 process critical=power(52%) energy=100
t=8930 A1 deposit critical=power(52%) energy=100
t=8946 A1 process critical=power(53%) energy=100
t=8955 A0 deposit critical=power(53%) energy=100
t=8967 A0 process critical=power(55%) energy=100
t=8991 A1 deposit critical=power(55%) energy=100
t=9008 A1 process critical=power(56%) energy=100
t=9016 A0 deposit critical=power(56%) energy=100
t=9034 A0 process critical=power(58%) energy=100
t=9050 A1 deposit critical=power(58%) energy=100
t=9067 A1 process critical=power(59%) energy=100
t=9077 A0 deposit critical=power(59%) energy=100
t=9101 A1 deposit critical=power(61%) energy=100
t=9270 A1 gather critical=thermal(59%) energy=100
t=9289 A0 gather critical=thermal(59%) energy=100
t=9299 A1 gather critical=thermal(59%) energy=99
t=9317 A0 gather critical=thermal(59%) energy=100
t=9328 A1 gather critical=thermal(59%) energy=98
t=9342 A0 gather critical=thermal(59%) energy=99
t=9355 A1 gather critical=thermal(58%) energy=97
t=9369 A0 gather critical=thermal(58%) energy=99
t=9584 A1 noop critical=power(55%) energy=90
t=9608 A1 process critical=power(54%) energy=94
t=9647 A0 noop critical=power(54%) energy=92
t=9657 A1 deposit critical=power(54%) energy=100
t=9672 A0 process critical=power(53%) energy=95
t=9675 A1 process critical=power(53%) energy=100
t=9707 A0 deposit critical=power(53%) energy=100
t=9714 A1 deposit critical=power(57%) energy=100
t=9735 A0 process critical=power(56%) energy=100
t=9756 A1 process critical=power(56%) energy=100
t=9773 A0 deposit critical=power(56%) energy=100
t=9774 A0 process critical=power(58%) energy=100
t=9794 A1 deposit critical=power(57%) energy=100
t=9795 A1 process critical=power(57%) energy=100
t=9808 A0 deposit critical=power(57%) energy=100
t=9824 A0 process critical=biofilter(59%) energy=100
t=9826 A1 deposit critical=biofilter(59%) energy=100
t=9858 A0 deposit critical=power(58%) energy=100
t=10118 A1 gather critical=power(56%) energy=100
t=10135 A1 gather critical=power(56%) energy=99
t=10154 A0 gather critical=power(55%) energy=100
t=10160 A1 gather critical=power(55%) energy=99
t=10179 A0 gather critical=power(55%) energy=99
t=10190 A1 gather critical=power(55%) energy=98
t=10204 A0 gather critical=power(55%) energy=99
t=10230 A0 gather critical=power(54%) energy=98
t=10575 A1 noop critical=power(49%) energy=91
t=10595 A1 process critical=power(48%) energy=94
t=10614 A0 noop critical=power(48%) energy=92
t=10625 A0 process critical=power(48%) energy=94
t=10640 A1 deposit critical=power(48%) energy=100
t=10647 A1 process critical=power(47%) energy=100
t=10667 A0 deposit critical=power(47%) energy=100
t=10682 A0 process critical=power(47%) energy=100
t=10700 A1 deposit critical=power(47%) energy=100
t=10717 A1 process critical=power(46%) energy=100
t=10731 A0 deposit critical=power(46%) energy=100
t=10756 A0 process critical=power(46%) energy=100
t=10757 A1 deposit critical=power(46%) energy=100
t=10769 A1 process critical=power(45%) energy=100
t=10789 A0 deposit critical=power(45%) energy=100
t=10800 A0 process critical=power(45%) energy=100
t=10812 A1 deposit critical=power(45%) energy=100
t=10848 A0 deposit critical=power(44%) energy=100
t=11029 A1 gather critical=power(41%) energy=100
t=11053 A1 gather critical=power(41%) energy=100
t=11066 A0 gather critical=power(41%) energy=100
t=11074 A1 gather critical=power(40%) energy=99
t=11089 A0 gather critical=power(40%) energy=100
t=11099 A1 gather critical=power(40%) energy=99
t=11117 A0 gather critical=power(40%) energy=99
t=11355 A1 noop critical=power(36%) energy=91
t=11367 A0 noop critical=power(36%) energy=92
t=11379 A1 process critical=power(35%) energy=95
t=11392 A0 process critical=power(35%) energy=95
t=11411 A1 deposit critical=power(35%) energy=99
t=11422 A1 process critical=power(41%) energy=100
t=11439 A0 deposit critical=power(40%) energy=100
t=11454 A0 process critical=power(42%) energy=100
t=11478 A1 deposit critical=power(42%) energy=100
t=11486 A1 process critical=power(44%) energy=100
t=11491 A0 deposit critical=power(44%) energy=100
t=11501 A0 process critical=power(45%) energy=100
t=11519 A1 deposit critical=power(45%) energy=100
t=11520 A1 process critical=power(47%) energy=100
t=11538 A0 deposit critical=power(47%) energy=100
t=11573 A1 deposit critical=power(48%) energy=100
t=11745 A0 gather critical=power(47%) energy=100
t=11762 A0 gather critical=power(47%) energy=100
t=11787 A1 gather critical=power(47%) energy=100
t=11804 A0 gather critical=power(46%) energy=99
t=11833 A1 gather critical=power(46%) energy=100
t=11844 A0 gather critical=power(46%) energy=99
t=11855 A1 gather critical=power(46%) energy=99
t=11893 A1 gather critical=power(45%) energy=99
t=12102 A0 noop critical=power(42%) energy=91
t=12110 A0 process critical=power(41%) energy=92
t=12143 A0 deposit critical=power(41%) energy=96
t=12158 A1 noop critical=power(45%) energy=92
t=12159 A0 process critical=power(45%) energy=99
t=12177 A1 process critical=power(44%) energy=95
t=12194 A0 deposit critical=power(44%) energy=100
t=12213 A0 process critical=power(46%) energy=100
t=12218 A1 deposit critical=power(46%) energy=100
t=12233 A1 process critical=power(47%) energy=100
t=12258 A0 deposit critical=power(47%) energy=100
t=12276 A0 process critical=biofilter(48%) energy=100
t=12281 A1 deposit critical=biofilter(48%) energy=100
t=12287 A1 process critical=biofilter(47%) energy=100
t=12313 A0 deposit critical=biofilter(47%) energy=100
t=12348 A1 deposit critical=biofilter(47%) energy=100
t=12362 A1 process critical=biofilter(47%) energy=100
t=12398 A1 deposit critical=biofilter(47%) energy=100
t=12605 A0 gather critical=biofilter(46%) energy=100
t=12630 A0 gather critical=biofilter(46%) energy=99
t=12650 A0 gather critical=biofilter(46%) energy=99
t=12673 A0 gather critical=biofilter(46%) energy=98
t=12692 A1 gather critical=biofilter(46%) energy=100
t=12719 A1 gather critical=biofilter(45%) energy=99
t=12754 A1 gather critical=biofilter(45%) energy=99
t=12770 A1 gather critical=biofilter(45%) energy=98
t=13060 A0 noop critical=power(44%) energy=90
t=13081 A0 process critical=power(43%) energy=93
t=13123 A0 deposit critical=power(43%) energy=99
t=13127 A0 process critical=power(43%) energy=100
t=13162 A1 noop critical=power(42%) energy=92
t=13181 A0 deposit critical=power(42%) energy=100
t=13182 A1 process critical=power(42%) energy=95
t=13188 A0 process critical=power(42%) energy=100
t=13216 A1 deposit critical=power(41%) energy=99
t=13221 A1 process critical=power(41%) energy=100
t=13228 A0 deposit critical=power(41%) energy=100
t=13245 A0 process critical=power(41%) energy=100
t=13261 A1 deposit critical=power(41%) energy=100
t=13287 A1 process critical=power(40%) energy=100
t=13307 A0 deposit critical=power(40%) energy=100
t=13345 A1 deposit critical=power(39%) energy=100
t=13351 A1 process critical=power(39%) energy=100
t=13394 A1 deposit critical=power(38%) energy=100
t=13513 A0 gather critical=power(36%) energy=100
t=13549 A0 gather critical=power(36%) energy=100
t=13570 A0 gather critical=power(35%) energy=99
t=13597 A0 gather critical=power(35%) energy=99
t=13622 A1 gather critical=power(35%) energy=100
t=13640 A1 gather critical=power(34%) energy=100
t=13661 A1 gather critical=power(34%) energy=99
t=13684 A1 gather critical=power(34%) energy=99
t=13857 A0 noop critical=power(31%) energy=93
t=13878 A0 process critical=power(30%) energy=96
t=13910 A0 deposit critical=power(30%) energy=100
t=13936 A0 process critical=power(35%) energy=100
t=13950 A1 noop critical=power(35%) energy=92
t=13958 A1 process critical=power(35%) energy=93
t=13967 A0 deposit critical=power(35%) energy=100
t=13987 A0 process critical=power(37%) energy=100
t=14003 A1 deposit critical=power(36%) energy=99
t=14026 A1 process critical=power(38%) energy=100
t=14037 A0 deposit critical=power(38%) energy=100
t=14056 A0 process critical=power(39%) energy=100
t=14074 A1 deposit critical=power(39%) energy=100
t=14101 A1 process critical=power(41%) energy=100
t=14115 A0 deposit critical=power(41%) energy=100
t=14132 A1 deposit critical=power(42%) energy=100
t=14139 A1 process critical=power(44%) energy=100
t=14182 A1 deposit critical=power(43%) energy=100
t=14319 A0 gather critical=power(43%) energy=100
t=14340 A0 gather critical=power(43%) energy=100
t=14382 A1 gather critical=power(42%) energy=100
t=14415 A1 gather critical=power(42%) energy=100
t=14432 A1 gather critical=power(41%) energy=99
t=14454 A1 gather critical=power(41%) energy=99
t=14577 A0 noop critical=power(39%) energy=90
t=14595 A0 process critical=power(39%) energy=93
t=14631 A0 deposit critical=power(38%) energy=98
t=14646 A0 process critical=power(42%) energy=100
t=14689 A0 deposit critical=power(41%) energy=100
t=14726 A1 noop critical=power(42%) energy=92
t=14737 A1 process critical=power(42%) energy=94
t=14775 A1 deposit critical=power(42%) energy=99
t=14793 A1 process critical=power(43%) energy=100
t=14827 A1 deposit critical=power(43%) energy=100
t=14830 A1 process critical=power(45%) energy=100
t=14868 A1 deposit critical=power(44%) energy=100
t=14883 A1 process critical=power(46%) energy=100
t=14892 A0 gather critical=power(46%) energy=100
t=14916 A1 deposit critical=power(45%) energy=100
t=14941 A0 gather critical=power(47%) energy=100
t=14971 A0 gather critical=power(46%) energy=99
t=14999 A0 gather critical=power(46%) energy=99
t=15150 A1 gather critical=power(44%) energy=100
t=15177 A1 gather critical=power(43%) energy=100
t=15203 A1 gather critical=power(43%) energy=99
t=15230 A1 gather critical=power(42%) energy=99
t=15255 A0 noop critical=power(42%) energy=92
t=15274 A0 process critical=power(42%) energy=95
t=15319 A0 deposit critical=power(41%) energy=100
t=15331 A0 process critical=power(43%) energy=100
t=15362 A0 deposit critical=power(42%) energy=100
t=15374 A0 process critical=power(44%) energy=100
t=15414 A0 deposit critical=power(43%) energy=100
t=15415 A0 process critical=power(45%) energy=100
t=15454 A0 deposit critical=power(45%) energy=100
t=15496 A1 noop critical=power(46%) energy=92
t=15508 A1 process critical=power(46%) energy=94
t=15547 A1 deposit critical=power(45%) energy=99
t=15564 A1 process critical=power(47%) energy=100
t=15604 A1 deposit critical=power(46%) energy=100
t=15633 A1 process critical=power(48%) energy=100
t=15662 A0 gather critical=power(47%) energy=100
t=15671 A1 deposit critical=power(47%) energy=100
t=15690 A1 process critical=power(49%) energy=100
t=15712 A0 gather critical=power(48%) energy=100
t=15726 A1 deposit critical=power(48%) energy=100
t=15751 A0 gather critical=power(50%) energy=99
t=15925 A1 gather critical=power(47%) energy=100
t=15956 A1 gather critical=power(46%) energy=100
t=15984 A1 gather critical=power(46%) energy=99
t=16008 A0 noop critical=power(45%) energy=93
t=16022 A1 gather critical=power(45%) energy=99
t=16036 A0 process critical=power(45%) energy=97
t=16067 A0 deposit critical=power(45%) energy=100
t=16075 A0 process critical=power(46%) energy=100
t=16111 A0 deposit critical=power(46%) energy=100
t=16125 A0 process critical=thermal(47%) energy=100
t=16159 A0 deposit critical=thermal(46%) energy=100
t=16279 A1 noop critical=thermal(45%) energy=91
t=16294 A1 process critical=thermal(45%) energy=93
t=16327 A1 deposit critical=thermal(45%) energy=97
t=16341 A1 process critical=thermal(45%) energy=99
t=16347 A0 gather critical=thermal(45%) energy=100
t=16368 A0 gather critical=thermal(44%) energy=99
t=16382 A1 deposit critical=thermal(44%) energy=100
t=16391 A1 process critical=thermal(44%) energy=100
t=16409 A0 gather critical=thermal(44%) energy=98
t=16434 A1 deposit critical=thermal(44%) energy=100
t=16457 A0 gather critical=thermal(43%) energy=97
t=16462 A1 process critical=thermal(43%) energy=100
t=16508 A1 deposit critical=thermal(43%) energy=100
t=16686 A0 noop critical=thermal(41%) energy=91
t=16703 A1 gather critical=thermal(41%) energy=100
t=16712 A0 process critical=thermal(41%) energy=95
t=16730 A1 gather critical=thermal(41%) energy=99
t=16746 A0 deposit critical=thermal(41%) energy=99
t=16751 A1 gather critical=thermal(44%) energy=98
t=16752 A0 process critical=thermal(44%) energy=100
t=16783 A1 gather critical=thermal(44%) energy=97
t=16791 A0 deposit critical=thermal(44%) energy=100
t=16802 A0 process critical=power(46%) energy=100
t=16842 A0 deposit critical=power(46%) energy=100
t=16846 A0 process critical=power(46%) energy=100
t=16889 A0 deposit critical=power(45%) energy=100
t=17020 A1 noop critical=power(43%) energy=90
t=17034 A1 process critical=power(43%) energy=92
t=17077 A1 deposit critical=power(42%) energy=98
t=17078 A1 process critical=power(42%) energy=98
t=17104 A0 gather critical=power(41%) energy=100
t=17117 A1 deposit critical=power(41%) energy=100
t=17134 A1 process critical=power(41%) energy=100
t=17155 A0 gather critical=power(41%) energy=100
t=17168 A1 deposit critical=power(40%) energy=100
t=17179 A1 process critical=power(40%) energy=100
t=17199 A0 gather critical=power(40%) energy=99
t=17214 A1 deposit critical=power(40%) energy=100
t=17223 A0 gather critical=power(40%) energy=99
t=17427 A1 gather critical=power(36%) energy=100
t=17448 A1 gather critical=power(36%) energy=100
t=17467 A1 gather critical=power(36%) energy=99
t=17485 A0 noop critical=power(35%) energy=92
t=17508 A1 gather critical=power(35%) energy=99
t=17535 A0 process critical=power(34%) energy=99
t=17585 A0 deposit critical=power(34%) energy=100
t=17599 A0 process critical=power(37%) energy=100
t=17631 A0 deposit critical=power(37%) energy=100
t=17648 A0 process critical=power(39%) energy=100
t=17691 A0 deposit critical=power(38%) energy=100
t=17703 A0 process critical=power(40%) energy=100
t=17743 A0 deposit critical=power(39%) energy=100
t=17764 A1 noop critical=power(41%) energy=90
t=17766 A1 process critical=power(41%) energy=91
t=17806 A1 deposit critical=power(40%) energy=96
t=17811 A1 process critical=power(42%) energy=97
t=17853 A1 deposit critical=power(41%) energy=100
t=17860 A1 process critical=power(43%) energy=100
t=17903 A1 deposit critical=power(42%) energy=100
t=17905 A1 process critical=power(44%) energy=100
t=17949 A1 deposit critical=power(44%) energy=100
t=17965 A0 gather critical=power(45%) energy=100
t=17993 A0 gather critical=power(45%) energy=100
