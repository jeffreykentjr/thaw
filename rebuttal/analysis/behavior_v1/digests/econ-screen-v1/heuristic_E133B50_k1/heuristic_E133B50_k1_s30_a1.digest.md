## H. HEADER
t=0-14032 unit_id=econ-screen-v1/heuristic_E133B50_k1/s30_a1 controller=heuristic condition=heuristic_E133B50_k1 config=econ_m133_b50_1x arm=k1 K=None jitter_cv=0.5 seed=30
t=0-14032 outcome=loss survival=14032/18000 realized_gap=? cv=? dispatches=0 log_steps=326 deposits(bin)=89
t=0-14032 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-14032 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-14032 digest_version=1.1 est_tokens=6269 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=47 P=21 B=15 (OBS t=2000) I=100.0
t=3600 20% T=40 P=32 B=28 (OBS t=3500) I=100.0
t=5400 30% T=34 P=37 B=39 (OBS t=5500) I=100.0
t=7200 40% T=29 P=29 B=36 (OBS t=7000) I=100.0
t=9000 50% T=21 P=19 B=31 (OBS t=9000) I=100.0
t=10800 60% T=14 P=10 B=27 (OBS t=11000) I=100.0
t=12600 70% T=7 P=5 B=23 (OBS t=12500) I=100.0
t=1616 power first <= 25% (controller critical= readout)
t=12438 power first <= 10% (controller critical= readout)
t=13422 power first <= 0% (controller critical= readout)
t=13736 thermal first <= 25% (controller critical= readout)
t=13736 thermal first <= 10% (controller critical= readout)
t=13989 thermal first <= 0% (controller critical= readout)
t=13415 integrity first < 100 (99.90)
t=14032 integrity floor 0.00
t=14032 DEATH killing lane (last critical readout): thermal (0% at t=14020)

## T. TRIP/CYCLE TABLE
t=21-600 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=600-1445 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1445-2084 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2084-2929 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=2929-3568 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3568-4413 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4413-4869 A0.C7 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=4869-5361 A0.C8 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=5361-5843 A0.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=5843-6263 A0.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6263-6755 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=6755-7175 A0.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7175-7667 A0.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7667-8159 A0.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8159-8651 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8651-9143 A0.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9143-9635 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9635-10055 A0.C18 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=10055-10547 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10547-11039 A0.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11039-11531 A0.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11531-12023 A0.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12023-12515 A0.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12515-13007 A0.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13007-13595 A0.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13595-14032 A0.C26 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x1
t=0-14032 A0 SUMMARY cycles=26 gathers/trip={1: 18, 2: 2, 4: 6} zone_lanes={'T': 11, 'B/T': 12, 'P': 23} mean_cycle=539t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 46, 'noop': 26, 'process': 45, 'deposit': 44}
t=22-601 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=601-1446 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1446-2085 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2085-2930 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=2930-3569 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3569-4414 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4414-4836 A1.C7 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=4836-5424 A1.C8 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=5424-5844 A1.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5844-6264 A1.C10 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=6264-6756 A1.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=6756-7176 A1.C12 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=7176-7668 A1.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7668-8160 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8160-8652 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8652-9144 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9144-9636 A1.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9636-10056 A1.C18 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=10056-10548 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10548-11040 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11040-11532 A1.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11532-12024 A1.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12024-12516 A1.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12516-13008 A1.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13008-13596 A1.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13596-14032 A1.C26 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1
t=0-14032 A1 SUMMARY cycles=26 gathers/trip={1: 19, 3: 1, 4: 6} zone_lanes={'T': 10, 'B/T': 12, 'P': 24} mean_cycle=539t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 46, 'noop': 26, 'process': 46, 'deposit': 45}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=13415-13573 E.2 integrity 100.0->84.1 (declining)
t=13422 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=13817-14032 E.4 integrity 84.1->0.0 (declining, until end)
t=13989 E.5 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=14032 E.6 end of metrics log outcome=loss
t=13178-14032 TERMINAL SEGMENT (last 15 logged steps):
t=13178 A0 gather critical=power(4%) energy=100
t=13179 A1 gather critical=power(4%) energy=100
t=13422 A0 noop critical=power(0%) energy=92
t=13434 A1 noop critical=power(0%) energy=93
t=13446 A0 process critical=power(0%) energy=95
t=13447 A1 process critical=power(0%) energy=95
t=13573 A0 deposit critical=power(0%) energy=100
t=13574 A1 deposit critical=power(2%) energy=100
t=13736 A0 gather critical=thermal(1%) energy=100
t=13737 A1 gather critical=thermal(1%) energy=100
t=13752 A0 gather critical=thermal(1%) energy=99
t=13989 A1 noop critical=thermal(0%) energy=90
t=14001 A1 process critical=thermal(0%) energy=91
t=14019 A0 noop critical=thermal(0%) energy=90
t=14020 A0 process critical=thermal(0%) energy=90

## C. CONTROLLER TURN USE
t=0-1800 log_steps=62 {'move_to': 2, 'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=52 | per-agent A0:31 A1:31
t=1800-3600 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=3600-5400 log_steps=50 {'gather': 15, 'noop': 6, 'process': 15, 'deposit': 14} bin_action_starts=41 | per-agent A0:24 A1:26
t=5400-7200 log_steps=33 {'deposit': 9, 'gather': 8, 'noop': 8, 'process': 8} bin_action_starts=33 | per-agent A0:16 A1:17
t=7200-9000 log_steps=26 {'gather': 8, 'noop': 6, 'process': 6, 'deposit': 6} bin_action_starts=28 | per-agent A0:13 A1:13
t=9000-10800 log_steps=32 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=32 | per-agent A0:16 A1:16
t=10800-12600 log_steps=30 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 6} bin_action_starts=28 | per-agent A0:15 A1:15
t=12600-14400 log_steps=23 {'gather': 7, 'noop': 6, 'process': 6, 'deposit': 4} bin_action_starts=23 | per-agent A0:12 A1:11
t=0-14032 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:1 4000:2 5000:1 6000:1 13000:1
t=0-14032 gathers in a zone not serving the critical lane at dispatch: 13/92

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=2 A1 move_to critical=thermal(40%) energy=100
t=162 A0 gather critical=thermal(38%) energy=100
t=163 A1 gather critical=thermal(38%) energy=100
t=178 A0 gather critical=thermal(38%) energy=99
t=179 A1 gather critical=thermal(38%) energy=99
t=194 A0 gather critical=thermal(38%) energy=98
t=195 A1 gather critical=thermal(38%) energy=98
t=210 A0 gather critical=thermal(38%) energy=97
t=211 A1 gather critical=thermal(38%) energy=97
t=424 A0 noop critical=thermal(36%) energy=91
t=436 A1 noop critical=thermal(36%) energy=92
t=448 A0 process critical=thermal(36%) energy=94
t=449 A1 process critical=thermal(36%) energy=94
t=479 A0 deposit critical=thermal(35%) energy=98
t=480 A1 deposit critical=biofilter(38%) energy=98
t=481 A0 process critical=biofilter(38%) energy=99
t=482 A1 process critical=biofilter(38%) energy=99
t=512 A0 deposit critical=biofilter(38%) energy=100
t=513 A1 deposit critical=biofilter(38%) energy=100
t=514 A0 process critical=biofilter(38%) energy=100
t=515 A1 process critical=biofilter(38%) energy=100
t=545 A0 deposit critical=biofilter(37%) energy=100
t=546 A1 deposit critical=biofilter(37%) energy=100
t=547 A0 process critical=biofilter(37%) energy=100
t=548 A1 process critical=biofilter(37%) energy=100
t=578 A0 deposit critical=biofilter(37%) energy=100
t=579 A1 deposit critical=biofilter(37%) energy=100
t=850 A0 gather critical=power(36%) energy=100
t=851 A1 gather critical=power(36%) energy=100
t=866 A0 gather critical=power(36%) energy=99
t=867 A1 gather critical=power(36%) energy=99
t=882 A0 gather critical=power(36%) energy=99
t=883 A1 gather critical=power(36%) energy=99
t=898 A0 gather critical=power(35%) energy=98
t=899 A1 gather critical=power(35%) energy=98
t=1269 A0 noop critical=power(29%) energy=91
t=1281 A1 noop critical=power(29%) energy=92
t=1293 A0 process critical=power(29%) energy=94
t=1294 A1 process critical=power(29%) energy=94
t=1324 A0 deposit critical=power(28%) energy=98
t=1325 A1 deposit critical=power(28%) energy=98
t=1326 A0 process critical=power(28%) energy=98
t=1327 A1 process critical=power(28%) energy=98
t=1357 A0 deposit critical=power(28%) energy=100
t=1358 A1 deposit critical=power(28%) energy=100
t=1359 A0 process critical=power(28%) energy=100
t=1360 A1 process critical=power(28%) energy=100
t=1390 A0 deposit critical=power(27%) energy=100
t=1391 A1 deposit critical=power(27%) energy=100
t=1392 A0 process critical=power(27%) energy=100
t=1393 A1 process critical=power(27%) energy=100
t=1423 A0 deposit critical=power(27%) energy=100
t=1424 A1 deposit critical=power(27%) energy=100
t=1616 A0 gather critical=power(23%) energy=100
t=1617 A1 gather critical=power(23%) energy=100
t=1632 A0 gather critical=power(23%) energy=100
t=1633 A1 gather critical=power(23%) energy=100
t=1648 A0 gather critical=power(23%) energy=99
t=1649 A1 gather critical=power(23%) energy=99
t=1664 A0 gather critical=power(23%) energy=99
t=1665 A1 gather critical=power(23%) energy=99
t=1908 A0 noop critical=power(19%) energy=91
t=1920 A1 noop critical=power(19%) energy=92
t=1932 A0 process critical=power(18%) energy=94
t=1933 A1 process critical=power(18%) energy=94
t=1963 A0 deposit critical=power(18%) energy=98
t=1964 A1 deposit critical=power(24%) energy=98
t=1965 A0 process critical=power(30%) energy=98
t=1966 A1 process critical=power(30%) energy=98
t=1996 A0 deposit critical=power(29%) energy=100
t=1997 A1 deposit critical=biofilter(31%) energy=100
t=1998 A0 process critical=biofilter(31%) energy=100
t=1999 A1 process critical=biofilter(31%) energy=100
t=2029 A0 deposit critical=biofilter(31%) energy=100
t=2030 A1 deposit critical=biofilter(31%) energy=100
t=2031 A0 process critical=biofilter(31%) energy=100
t=2032 A1 process critical=biofilter(31%) energy=100
t=2062 A0 deposit critical=biofilter(31%) energy=100
t=2063 A1 deposit critical=biofilter(31%) energy=100
t=2334 A0 gather critical=biofilter(29%) energy=100
t=2335 A1 gather critical=biofilter(29%) energy=100
t=2350 A0 gather critical=biofilter(29%) energy=99
t=2351 A1 gather critical=biofilter(29%) energy=99
t=2366 A0 gather critical=biofilter(29%) energy=99
t=2367 A1 gather critical=biofilter(29%) energy=99
t=2382 A0 gather critical=biofilter(29%) energy=98
t=2383 A1 gather critical=biofilter(29%) energy=98
t=2753 A0 noop critical=biofilter(27%) energy=91
t=2765 A1 noop critical=biofilter(27%) energy=93
t=2777 A0 process critical=biofilter(27%) energy=95
t=2778 A1 process critical=biofilter(27%) energy=95
t=2808 A0 deposit critical=biofilter(27%) energy=99
t=2809 A1 deposit critical=biofilter(31%) energy=99
t=2810 A0 process critical=biofilter(35%) energy=99
t=2811 A1 process critical=biofilter(35%) energy=99
t=2841 A0 deposit critical=biofilter(35%) energy=100
t=2842 A1 deposit critical=biofilter(39%) energy=100
t=2843 A0 process critical=biofilter(43%) energy=100
t=2844 A1 process critical=biofilter(43%) energy=100
t=2874 A0 deposit critical=biofilter(43%) energy=100
t=2875 A1 deposit critical=biofilter(47%) energy=100
t=2876 A0 process critical=biofilter(51%) energy=100
t=2877 A1 process critical=biofilter(51%) energy=100
t=2907 A0 deposit critical=power(50%) energy=100
t=2908 A1 deposit critical=power(50%) energy=100
t=3100 A0 gather critical=power(47%) energy=100
t=3101 A1 gather critical=power(47%) energy=100
t=3116 A0 gather critical=power(47%) energy=100
t=3117 A1 gather critical=power(47%) energy=100
t=3132 A0 gather critical=power(47%) energy=99
t=3133 A1 gather critical=power(47%) energy=99
t=3148 A0 gather critical=power(46%) energy=99
t=3149 A1 gather critical=power(46%) energy=99
t=3392 A0 noop critical=power(42%) energy=91
t=3404 A1 noop critical=power(42%) energy=92
t=3416 A0 process critical=power(42%) energy=94
t=3417 A1 process critical=power(42%) energy=94
t=3447 A0 deposit critical=power(41%) energy=98
t=3448 A1 deposit critical=power(47%) energy=98
t=3449 A0 process critical=power(53%) energy=98
t=3450 A1 process critical=power(53%) energy=98
t=3480 A0 deposit critical=power(53%) energy=100
t=3481 A1 deposit critical=biofilter(56%) energy=100
t=3482 A0 process critical=biofilter(56%) energy=100
t=3483 A1 process critical=biofilter(56%) energy=100
t=3513 A0 deposit critical=biofilter(56%) energy=100
t=3514 A1 deposit critical=biofilter(56%) energy=100
t=3515 A0 process critical=biofilter(56%) energy=100
t=3516 A1 process critical=biofilter(56%) energy=100
t=3546 A0 deposit critical=biofilter(56%) energy=100
t=3547 A1 deposit critical=biofilter(56%) energy=100
t=3818 A0 gather critical=biofilter(54%) energy=100
t=3819 A1 gather critical=biofilter(54%) energy=100
t=3834 A0 gather critical=biofilter(54%) energy=99
t=3835 A1 gather critical=biofilter(54%) energy=99
t=3850 A0 gather critical=biofilter(54%) energy=99
t=3851 A1 gather critical=biofilter(54%) energy=99
t=3866 A0 gather critical=biofilter(54%) energy=98
t=3867 A1 gather critical=biofilter(54%) energy=98
t=4237 A0 noop critical=biofilter(53%) energy=91
t=4249 A1 noop critical=biofilter(52%) energy=93
t=4261 A0 process critical=biofilter(52%) energy=95
t=4262 A1 process critical=biofilter(52%) energy=95
t=4292 A0 deposit critical=biofilter(52%) energy=99
t=4293 A1 deposit critical=biofilter(56%) energy=99
t=4294 A0 process critical=biofilter(60%) energy=99
t=4295 A1 process critical=biofilter(60%) energy=99
t=4325 A0 deposit critical=biofilter(60%) energy=100
t=4326 A1 deposit critical=biofilter(64%) energy=100
t=4327 A0 process critical=biofilter(68%) energy=100
t=4328 A1 process critical=biofilter(68%) energy=100
t=4358 A0 deposit critical=biofilter(68%) energy=100
t=4359 A1 deposit critical=thermal(71%) energy=100
t=4360 A0 process critical=thermal(71%) energy=100
t=4361 A1 process critical=thermal(71%) energy=100
t=4391 A0 deposit critical=thermal(70%) energy=100
t=4392 A1 deposit critical=thermal(70%) energy=100
t=4554 A0 gather critical=thermal(69%) energy=100
t=4555 A1 gather critical=thermal(69%) energy=100
t=4570 A0 gather critical=thermal(69%) energy=99
t=4759 A1 noop critical=thermal(67%) energy=92
t=4771 A0 noop critical=thermal(67%) energy=90
t=4783 A1 process critical=thermal(66%) energy=95
t=4784 A0 process critical=thermal(66%) energy=92
t=4814 A1 deposit critical=thermal(66%) energy=99
t=4815 A0 deposit critical=power(67%) energy=96
t=4817 A0 process critical=power(67%) energy=97
t=4848 A0 deposit critical=power(66%) energy=100
t=5007 A1 gather critical=power(64%) energy=100
t=5023 A1 gather critical=power(64%) energy=100
t=5039 A1 gather critical=power(63%) energy=99
t=5040 A0 gather critical=power(63%) energy=100
t=5283 A1 noop critical=power(59%) energy=91
t=5295 A0 noop critical=power(59%) energy=93
t=5307 A1 process critical=power(59%) energy=94
t=5308 A0 process critical=power(59%) energy=95
t=5338 A1 deposit critical=power(58%) energy=98
t=5339 A0 deposit critical=power(64%) energy=99
t=5340 A1 process critical=power(66%) energy=99
t=5371 A1 deposit critical=power(66%) energy=100
t=5372 A1 process critical=thermal(69%) energy=100
t=5403 A1 deposit critical=thermal(68%) energy=100
t=5532 A0 gather critical=thermal(67%) energy=100
t=5565 A1 gather critical=thermal(67%) energy=100
t=5766 A0 noop critical=thermal(65%) energy=90
t=5778 A1 noop critical=thermal(64%) energy=93
t=5790 A0 process critical=thermal(64%) energy=94
t=5791 A1 process critical=thermal(64%) energy=95
t=5821 A0 deposit critical=thermal(64%) energy=98
t=5822 A1 deposit critical=thermal(64%) energy=99
t=5984 A0 gather critical=thermal(64%) energy=100
t=5985 A1 gather critical=thermal(64%) energy=100
t=6186 A0 noop critical=thermal(62%) energy=91
t=6198 A1 noop critical=thermal(62%) energy=93
t=6210 A0 process critical=thermal(62%) energy=95
t=6211 A1 process critical=thermal(62%) energy=95
t=6241 A0 deposit critical=thermal(62%) energy=99
t=6242 A1 deposit critical=power(64%) energy=99
t=6434 A0 gather critical=power(60%) energy=100
t=6435 A1 gather critical=power(60%) energy=100
t=6678 A0 noop critical=power(56%) energy=92
t=6690 A1 noop critical=power(56%) energy=93
t=6702 A0 process critical=power(56%) energy=95
t=6703 A1 process critical=power(56%) energy=95
t=6733 A0 deposit critical=power(56%) energy=99
t=6734 A1 deposit critical=power(60%) energy=99
t=6896 A0 gather critical=power(59%) energy=100
t=6897 A1 gather critical=power(59%) energy=100
t=7098 A0 noop critical=power(56%) energy=91
t=7110 A1 noop critical=power(55%) energy=93
t=7122 A0 process critical=power(55%) energy=95
t=7123 A1 process critical=power(55%) energy=95
t=7153 A0 deposit critical=power(55%) energy=99
t=7154 A1 deposit critical=power(55%) energy=99
t=7346 A0 gather critical=power(52%) energy=100
t=7347 A1 gather critical=power(52%) energy=100
t=7590 A0 noop critical=power(48%) energy=92
t=7602 A1 noop critical=power(47%) energy=93
t=7614 A0 process critical=power(47%) energy=95
t=7615 A1 process critical=power(47%) energy=95
t=7645 A0 deposit critical=power(47%) energy=99
t=7646 A1 deposit critical=power(51%) energy=99
t=7838 A0 gather critical=power(49%) energy=100
t=7839 A1 gather critical=power(49%) energy=100
t=8082 A0 noop critical=power(45%) energy=92
t=8094 A1 noop critical=power(45%) energy=93
t=8106 A0 process critical=power(45%) energy=95
t=8107 A1 process critical=power(45%) energy=95
t=8137 A0 deposit critical=power(45%) energy=99
t=8138 A1 deposit critical=power(47%) energy=99
t=8330 A0 gather critical=power(45%) energy=100
t=8331 A1 gather critical=power(45%) energy=100
t=8574 A0 noop critical=power(41%) energy=92
t=8586 A1 noop critical=power(41%) energy=93
t=8598 A0 process critical=power(41%) energy=95
t=8599 A1 process critical=power(41%) energy=95
t=8629 A0 deposit critical=power(40%) energy=99
t=8630 A1 deposit critical=power(42%) energy=99
t=8822 A0 gather critical=power(41%) energy=100
t=8823 A1 gather critical=power(41%) energy=100
t=9066 A0 noop critical=power(37%) energy=92
t=9078 A1 noop critical=power(37%) energy=93
t=9090 A0 process critical=power(37%) energy=95
t=9091 A1 process critical=power(37%) energy=95
t=9121 A0 deposit critical=power(36%) energy=99
t=9122 A1 deposit critical=power(38%) energy=99
t=9314 A0 gather critical=power(37%) energy=100
t=9315 A1 gather critical=power(37%) energy=100
t=9558 A0 noop critical=power(33%) energy=92
t=9570 A1 noop critical=power(33%) energy=93
t=9582 A0 process critical=power(33%) energy=95
t=9583 A1 process critical=power(33%) energy=95
t=9613 A0 deposit critical=power(32%) energy=99
t=9614 A1 deposit critical=power(34%) energy=99
t=9776 A0 gather critical=power(34%) energy=100
t=9777 A1 gather critical=power(34%) energy=100
t=9978 A0 noop critical=power(30%) energy=91
t=9990 A1 noop critical=power(30%) energy=93
t=10002 A0 process critical=power(30%) energy=95
t=10003 A1 process critical=power(30%) energy=95
t=10033 A0 deposit critical=power(29%) energy=99
t=10034 A1 deposit critical=power(29%) energy=99
t=10226 A0 gather critical=power(26%) energy=100
t=10227 A1 gather critical=power(26%) energy=100
t=10470 A0 noop critical=power(22%) energy=92
t=10482 A1 noop critical=power(22%) energy=93
t=10494 A0 process critical=power(22%) energy=95
t=10495 A1 process critical=power(22%) energy=95
t=10525 A0 deposit critical=power(21%) energy=99
t=10526 A1 deposit critical=power(25%) energy=99
t=10718 A0 gather critical=power(24%) energy=100
t=10719 A1 gather critical=power(24%) energy=100
t=10962 A0 noop critical=power(20%) energy=92
t=10974 A1 noop critical=power(20%) energy=93
t=10986 A0 process critical=power(20%) energy=95
t=10987 A1 process critical=power(20%) energy=95
t=11017 A0 deposit critical=power(19%) energy=99
t=11018 A1 deposit critical=power(21%) energy=99
t=11210 A0 gather critical=power(20%) energy=100
t=11211 A1 gather critical=power(20%) energy=100
t=11454 A0 noop critical=power(16%) energy=92
t=11466 A1 noop critical=power(16%) energy=93
t=11478 A0 process critical=power(16%) energy=95
t=11479 A1 process critical=power(16%) energy=95
t=11509 A0 deposit critical=power(15%) energy=99
t=11510 A1 deposit critical=power(17%) energy=99
t=11702 A0 gather critical=power(16%) energy=100
t=11703 A1 gather critical=power(16%) energy=100
t=11946 A0 noop critical=power(12%) energy=92
t=11958 A1 noop critical=power(12%) energy=93
t=11970 A0 process critical=power(12%) energy=95
t=11971 A1 process critical=power(12%) energy=95
t=12001 A0 deposit critical=power(11%) energy=99
t=12002 A1 deposit critical=power(13%) energy=99
t=12194 A0 gather critical=power(12%) energy=100
t=12195 A1 gather critical=power(12%) energy=100
t=12438 A0 noop critical=power(8%) energy=92
t=12450 A1 noop critical=power(8%) energy=93
t=12462 A0 process critical=power(8%) energy=95
t=12463 A1 process critical=power(8%) energy=95
t=12493 A0 deposit critical=power(7%) energy=99
t=12494 A1 deposit critical=power(9%) energy=99
t=12686 A0 gather critical=power(8%) energy=100
t=12687 A1 gather critical=power(8%) energy=100
t=12930 A0 noop critical=power(4%) energy=92
t=12942 A1 noop critical=power(4%) energy=93
t=12954 A0 process critical=power(4%) energy=95
t=12955 A1 process critical=power(4%) energy=95
t=12985 A0 deposit critical=power(3%) energy=99
t=12986 A1 deposit critical=power(5%) energy=99
t=13178 A0 gather critical=power(4%) energy=100
t=13179 A1 gather critical=power(4%) energy=100
t=13422 A0 noop critical=power(0%) energy=92
t=13434 A1 noop critical=power(0%) energy=93
t=13446 A0 process critical=power(0%) energy=95
t=13447 A1 process critical=power(0%) energy=95
t=13573 A0 deposit critical=power(0%) energy=100
t=13574 A1 deposit critical=power(2%) energy=100
t=13736 A0 gather critical=thermal(1%) energy=100
t=13737 A1 gather critical=thermal(1%) energy=100
t=13752 A0 gather critical=thermal(1%) energy=99
t=13989 A1 noop critical=thermal(0%) energy=90
t=14001 A1 process critical=thermal(0%) energy=91
t=14019 A0 noop critical=thermal(0%) energy=90
t=14020 A0 process critical=thermal(0%) energy=90
