## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k20/s30_a1 controller=heuristic condition=heuristic_E133B50_k20 config=econ_m133_b50_1x arm=k20 K=20 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=33.00 cv=1.13 dispatches=546 log_steps=472 deposits(bin)=142
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8040 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=33 B=15 (OBS t=2003) I=100.0
t=3600 20% T=16 P=20 B=28 (OBS t=3507) I=100.0
t=5400 30% T=17 P=28 B=23 (OBS t=5500) I=100.0
t=7200 40% T=22 P=15 B=20 (OBS t=7013) I=100.0
t=9000 50% T=24 P=15 B=23 (OBS t=9000) I=100.0
t=10800 60% T=19 P=16 B=19 (OBS t=11013) I=100.0
t=12600 70% T=16 P=14 B=15 (OBS t=12527) I=100.0
t=14400 80% T=27 P=9 B=13 (OBS t=14506) I=100.0
t=16200 90% T=20 P=6 B=9 (OBS t=16002) I=100.0
t=18000 100% T=34 P=4 B=5 (OBS t=18003) I=54.9
t=1568 power first <= 25% (controller critical= readout)
t=13777 power first <= 10% (controller critical= readout)
t=15150 biofilter first <= 25% (controller critical= readout)
t=16688 power first <= 0% (controller critical= readout)
t=17743 biofilter first <= 10% (controller critical= readout)
t=16708 integrity first < 100 (99.90)
t=17158 integrity floor 54.90
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1018 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 274t in 5 spans
t=1018-1985 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 277t in 5 spans
t=1985-3139 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 247t in 4 spans
t=3139-4000 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 165t in 3 spans
t=4000-4911 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 228t in 4 spans
t=4911-5751 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 235t in 5 spans
t=5751-6331 A0.C7 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 79t in 2 spans
t=6331-7338 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 219t in 5 spans
t=7338-8453 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 239t in 5 spans
t=8453-9325 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 186t in 4 spans
t=9325-10290 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 188t in 3 spans
t=10290-11217 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 281t in 5 spans
t=11217-12109 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 199t in 4 spans
t=12109-13249 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 239t in 4 spans
t=13249-14214 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 297t in 5 spans
t=14214-15189 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 239t in 4 spans
t=15189-16410 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 244t in 5 spans
t=16410-17487 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 284t in 5 spans
t=17487-18003 A0.C19 Z0>Z1 229t | gather x4 Z1(B/T)x4
t=0-18000 A0 SUMMARY cycles=19 gathers/trip={2: 1, 4: 18} zone_lanes={'T': 18, 'P': 36, 'B/T': 20} mean_cycle=946t idle=4120t (22.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 74, 'noop': 18, 'process': 70, 'deposit': 70}
t=33-1037 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 289t in 5 spans
t=1037-2023 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 283t in 5 spans
t=2023-3190 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 214t in 3 spans
t=3190-4092 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 219t in 5 spans
t=4092-5039 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 237t in 4 spans
t=5039-5905 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 117t in 3 spans
t=5905-6788 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 205t in 4 spans
t=6788-7621 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 88t in 2 spans
t=7621-8709 A1.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 189t in 5 spans
t=8709-9573 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 163t in 4 spans
t=9573-10471 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 198t in 4 spans
t=10471-11374 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 247t in 5 spans
t=11374-12250 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 5 spans
t=12250-13348 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 243t in 5 spans
t=13348-14255 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 243t in 5 spans
t=14255-15223 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 193t in 4 spans
t=15223-16467 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 274t in 5 spans
t=16467-17498 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 190t in 3 spans
t=17498-18003 A1.C19 Z0>Z1 229t | gather x4 Z1(B/T)x4
t=0-18000 A1 SUMMARY cycles=19 gathers/trip={4: 19} zone_lanes={'T': 20, 'P': 36, 'B/T': 20} mean_cycle=946t idle=3856t (21.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 76, 'noop': 18, 'process': 72, 'deposit': 72}

## E. EVENT LOG
t=0 E.1 warn: 4 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=16688 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=16708-17158 E.3 integrity 100.0->54.9 (declining)
t=18003 E.4 end of metrics log outcome=win
t=17439-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17439 A0 deposit critical=biofilter(12%) energy=100
t=17454 A1 deposit critical=biofilter(12%) energy=100
t=17743 A0 gather critical=biofilter(10%) energy=100
t=17769 A1 gather critical=biofilter(10%) energy=100
t=17791 A0 gather critical=biofilter(10%) energy=99
t=17811 A1 gather critical=biofilter(10%) energy=99
t=17836 A0 gather critical=biofilter(10%) energy=99
t=17861 A1 gather critical=biofilter(10%) energy=99
t=17885 A0 gather critical=biofilter(10%) energy=98
t=17917 A1 gather critical=power(10%) energy=98

## C. CONTROLLER TURN USE
t=0-1800 log_steps=46 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 13, 'deposit': 11} bin_action_starts=37 | per-agent A0:24 A1:22
t=1800-3600 log_steps=42 {'deposit': 13, 'process': 11, 'gather': 16, 'noop': 2} bin_action_starts=35 | per-agent A0:20 A1:22
t=3600-5400 log_steps=53 {'noop': 5, 'process': 16, 'deposit': 16, 'gather': 16} bin_action_starts=40 | per-agent A0:27 A1:26
t=5400-7200 log_steps=52 {'process': 17, 'deposit': 17, 'noop': 4, 'gather': 14} bin_action_starts=39 | per-agent A0:26 A1:26
t=7200-9000 log_steps=47 {'process': 14, 'deposit': 13, 'noop': 4, 'gather': 16} bin_action_starts=36 | per-agent A0:21 A1:26
t=9000-10800 log_steps=51 {'deposit': 16, 'process': 15, 'noop': 4, 'gather': 16} bin_action_starts=40 | per-agent A0:25 A1:26
t=10800-12600 log_steps=51 {'process': 16, 'deposit': 16, 'noop': 3, 'gather': 16} bin_action_starts=39 | per-agent A0:25 A1:26
t=12600-14400 log_steps=45 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 9} bin_action_starts=31 | per-agent A0:23 A1:22
t=14400-16200 log_steps=42 {'gather': 15, 'noop': 4, 'process': 12, 'deposit': 11} bin_action_starts=33 | per-agent A0:21 A1:21
t=16200-18000 log_steps=43 {'process': 12, 'deposit': 13, 'gather': 16, 'noop': 2} bin_action_starts=36 | per-agent A0:21 A1:22
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:1 4000:1 6000:1 7000:2 8000:1 11000:3 12000:2 15000:2 17000:2
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 24/150

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=13 A1 move_to critical=thermal(40%) energy=100
t=175 A0 gather critical=thermal(38%) energy=100
t=206 A1 gather critical=thermal(38%) energy=100
t=225 A0 gather critical=thermal(38%) energy=99
t=276 A1 gather critical=thermal(37%) energy=99
t=295 A0 gather critical=thermal(37%) energy=98
t=315 A1 gather critical=thermal(37%) energy=98
t=339 A0 gather critical=thermal(37%) energy=97
t=369 A1 gather critical=thermal(36%) energy=97
t=604 A0 noop critical=thermal(34%) energy=91
t=608 A1 noop critical=thermal(34%) energy=91
t=637 A0 process critical=thermal(34%) energy=96
t=665 A1 process critical=thermal(33%) energy=99
t=678 A0 deposit critical=thermal(33%) energy=100
t=716 A0 process critical=biofilter(37%) energy=100
t=741 A1 deposit critical=biofilter(37%) energy=100
t=756 A1 process critical=biofilter(37%) energy=100
t=783 A0 deposit critical=biofilter(36%) energy=100
t=807 A0 process critical=biofilter(36%) energy=100
t=820 A1 deposit critical=biofilter(36%) energy=100
t=856 A1 process critical=power(36%) energy=100
t=862 A0 deposit critical=power(36%) energy=100
t=891 A0 process critical=power(35%) energy=100
t=907 A1 deposit critical=power(35%) energy=100
t=939 A1 process critical=power(35%) energy=100
t=965 A0 deposit critical=power(34%) energy=100
t=999 A1 deposit critical=power(34%) energy=100
t=1205 A0 gather critical=power(30%) energy=100
t=1225 A1 gather critical=power(30%) energy=100
t=1253 A0 gather critical=power(29%) energy=100
t=1268 A1 gather critical=power(29%) energy=100
t=1274 A0 gather critical=power(29%) energy=99
t=1287 A1 gather critical=power(29%) energy=99
t=1290 A0 gather critical=power(29%) energy=99
t=1319 A1 gather critical=power(28%) energy=99
t=1568 A0 noop critical=power(24%) energy=91
t=1600 A1 noop critical=power(24%) energy=91
t=1617 A0 process critical=power(23%) energy=98
t=1630 A1 process critical=power(23%) energy=96
t=1664 A0 deposit critical=power(23%) energy=100
t=1691 A1 deposit critical=power(28%) energy=100
t=1717 A0 process critical=biofilter(32%) energy=100
t=1749 A1 process critical=biofilter(32%) energy=100
t=1772 A0 deposit critical=biofilter(32%) energy=100
t=1792 A0 process critical=biofilter(32%) energy=100
t=1822 A1 deposit critical=biofilter(32%) energy=100
t=1845 A0 deposit critical=biofilter(32%) energy=100
t=1851 A1 process critical=biofilter(31%) energy=100
t=1882 A0 process critical=biofilter(31%) energy=100
t=1904 A1 deposit critical=biofilter(31%) energy=100
t=1943 A1 process critical=biofilter(31%) energy=100
t=1964 A0 deposit critical=biofilter(31%) energy=100
t=1985 A1 deposit critical=biofilter(31%) energy=100
t=2252 A0 gather critical=biofilter(30%) energy=100
t=2288 A0 gather critical=biofilter(29%) energy=99
t=2289 A1 gather critical=biofilter(29%) energy=100
t=2321 A0 gather critical=biofilter(29%) energy=99
t=2329 A1 gather critical=biofilter(29%) energy=99
t=2360 A0 gather critical=biofilter(29%) energy=98
t=2381 A1 gather critical=biofilter(29%) energy=99
t=2408 A1 gather critical=biofilter(29%) energy=98
t=2732 A0 noop critical=biofilter(27%) energy=90
t=2752 A0 process critical=biofilter(27%) energy=93
t=2796 A1 noop critical=biofilter(27%) energy=92
t=2799 A0 deposit critical=biofilter(27%) energy=99
t=2817 A1 process critical=biofilter(31%) energy=95
t=2825 A0 process critical=biofilter(31%) energy=100
t=2874 A1 deposit critical=biofilter(31%) energy=100
t=2898 A0 deposit critical=biofilter(35%) energy=100
t=2924 A1 process critical=biofilter(39%) energy=100
t=2940 A0 process critical=biofilter(38%) energy=100
t=2974 A1 deposit critical=thermal(38%) energy=100
t=3002 A0 deposit critical=thermal(38%) energy=100
t=3016 A1 process critical=thermal(38%) energy=100
t=3032 A0 process critical=thermal(38%) energy=100
t=3049 A1 deposit critical=thermal(38%) energy=100
t=3065 A1 process critical=thermal(37%) energy=100
t=3090 A0 deposit critical=thermal(37%) energy=100
t=3135 A1 deposit critical=thermal(37%) energy=100
t=3293 A0 gather critical=thermal(35%) energy=100
t=3318 A0 gather critical=thermal(35%) energy=99
t=3338 A1 gather critical=thermal(35%) energy=100
t=3347 A0 gather critical=thermal(35%) energy=98
t=3387 A1 gather critical=thermal(34%) energy=99
t=3420 A0 gather critical=thermal(34%) energy=97
t=3443 A1 gather critical=thermal(34%) energy=98
t=3493 A1 gather critical=thermal(33%) energy=97
t=3660 A0 noop critical=thermal(31%) energy=90
t=3671 A0 process critical=thermal(31%) energy=92
t=3724 A0 deposit critical=thermal(31%) energy=99
t=3733 A1 noop critical=thermal(35%) energy=91
t=3750 A0 process critical=thermal(35%) energy=100
t=3771 A1 process critical=thermal(34%) energy=96
t=3790 A0 deposit critical=thermal(34%) energy=100
t=3804 A0 process critical=power(36%) energy=100
t=3823 A1 deposit critical=power(35%) energy=100
t=3842 A1 process critical=power(35%) energy=100
t=3873 A0 deposit critical=power(34%) energy=100
t=3902 A1 deposit critical=power(34%) energy=100
t=3919 A0 process critical=power(34%) energy=100
t=3952 A1 process critical=power(33%) energy=100
t=3969 A0 deposit critical=power(33%) energy=100
t=3990 A1 deposit critical=power(33%) energy=100
t=4008 A1 process critical=power(32%) energy=100
t=4047 A1 deposit critical=power(32%) energy=100
t=4182 A0 gather critical=power(29%) energy=100
t=4205 A0 gather critical=power(29%) energy=100
t=4230 A0 gather critical=power(29%) energy=99
t=4254 A0 gather critical=power(28%) energy=99
t=4287 A1 gather critical=power(28%) energy=100
t=4328 A1 gather critical=power(27%) energy=100
t=4350 A1 gather critical=power(27%) energy=99
t=4387 A1 gather critical=power(26%) energy=99
t=4541 A0 noop critical=power(24%) energy=91
t=4543 A0 process critical=power(23%) energy=91
t=4590 A0 deposit critical=power(23%) energy=97
t=4611 A0 process critical=power(28%) energy=100
t=4639 A1 noop critical=power(28%) energy=91
t=4674 A1 process critical=power(27%) energy=97
t=4696 A0 deposit critical=power(27%) energy=100
t=4723 A0 process critical=power(33%) energy=100
t=4752 A1 deposit critical=power(32%) energy=100
t=4782 A1 process critical=power(38%) energy=100
t=4790 A0 deposit critical=power(37%) energy=100
t=4798 A0 process critical=thermal(38%) energy=100
t=4820 A1 deposit critical=thermal(38%) energy=100
t=4835 A1 process critical=thermal(38%) energy=100
t=4850 A0 deposit critical=thermal(38%) energy=100
t=4921 A1 deposit critical=thermal(37%) energy=100
t=4950 A1 process critical=thermal(37%) energy=100
t=5012 A1 deposit critical=thermal(36%) energy=100
t=5056 A0 gather critical=thermal(35%) energy=100
t=5088 A0 gather critical=thermal(35%) energy=99
t=5110 A0 gather critical=thermal(35%) energy=98
t=5136 A0 gather critical=thermal(35%) energy=97
t=5217 A1 gather critical=thermal(34%) energy=100
t=5244 A1 gather critical=thermal(34%) energy=99
t=5283 A1 gather critical=thermal(33%) energy=98
t=5324 A1 gather critical=thermal(33%) energy=97
t=5376 A0 noop critical=thermal(32%) energy=93
t=5420 A0 process critical=thermal(32%) energy=100
t=5455 A0 deposit critical=thermal(31%) energy=100
t=5487 A0 process critical=thermal(33%) energy=100
t=5528 A0 deposit critical=thermal(33%) energy=100
t=5547 A0 process critical=thermal(35%) energy=100
t=5606 A1 noop critical=thermal(34%) energy=94
t=5635 A0 deposit critical=thermal(34%) energy=100
t=5645 A1 process critical=thermal(36%) energy=99
t=5662 A0 process critical=thermal(35%) energy=100
t=5680 A1 deposit critical=thermal(35%) energy=100
t=5693 A1 process critical=thermal(37%) energy=100
t=5714 A0 deposit critical=thermal(37%) energy=100
t=5761 A1 deposit critical=thermal(38%) energy=100
t=5772 A1 process critical=thermal(40%) energy=100
t=5811 A1 deposit critical=thermal(40%) energy=100
t=5826 A1 process critical=thermal(42%) energy=100
t=5861 A1 deposit critical=thermal(41%) energy=100
t=5911 A0 gather critical=thermal(43%) energy=100
t=5933 A0 gather critical=thermal(43%) energy=99
t=6069 A1 gather critical=thermal(41%) energy=100
t=6089 A1 gather critical=thermal(41%) energy=99
t=6127 A1 gather critical=thermal(41%) energy=98
t=6149 A0 noop critical=thermal(41%) energy=93
t=6166 A1 gather critical=thermal(40%) energy=97
t=6188 A0 process critical=thermal(40%) energy=98
t=6219 A0 deposit critical=thermal(40%) energy=100
t=6241 A0 process critical=thermal(42%) energy=100
t=6291 A0 deposit critical=thermal(41%) energy=100
t=6426 A1 noop critical=power(41%) energy=93
t=6443 A1 process critical=power(40%) energy=96
t=6483 A1 deposit critical=power(40%) energy=100
t=6514 A1 process critical=power(39%) energy=100
t=6531 A0 gather critical=power(39%) energy=100
t=6561 A1 deposit critical=power(38%) energy=100
t=6599 A0 gather critical=power(38%) energy=100
t=6637 A1 process critical=power(37%) energy=100
t=6660 A0 gather critical=power(37%) energy=99
t=6676 A1 deposit critical=power(37%) energy=100
t=6700 A0 gather critical=power(36%) energy=99
t=6706 A1 process critical=power(36%) energy=100
t=6743 A1 deposit critical=power(35%) energy=100
t=6960 A1 gather critical=power(32%) energy=100
t=6979 A0 noop critical=power(32%) energy=92
t=6992 A1 gather critical=power(31%) energy=100
t=7013 A0 process critical=power(31%) energy=97
t=7024 A1 gather critical=power(31%) energy=99
t=7047 A0 deposit critical=power(30%) energy=100
t=7070 A1 gather critical=power(36%) energy=99
t=7078 A0 process critical=power(36%) energy=100
t=7129 A0 deposit critical=power(35%) energy=100
t=7148 A0 process critical=biofilter(39%) energy=100
t=7191 A0 deposit critical=biofilter(39%) energy=100
t=7221 A0 process critical=biofilter(39%) energy=100
t=7276 A0 deposit critical=biofilter(39%) energy=100
t=7334 A1 noop critical=biofilter(38%) energy=90
t=7357 A1 process critical=biofilter(38%) energy=94
t=7409 A1 deposit critical=biofilter(38%) energy=100
t=7435 A1 process critical=biofilter(38%) energy=100
t=7470 A1 deposit critical=biofilter(38%) energy=100
t=7487 A1 process critical=biofilter(38%) energy=100
t=7522 A1 deposit critical=biofilter(37%) energy=100
t=7531 A1 process critical=biofilter(37%) energy=100
t=7578 A1 deposit critical=biofilter(37%) energy=100
t=7635 A0 gather critical=biofilter(37%) energy=100
t=7663 A0 gather critical=biofilter(37%) energy=99
t=7682 A0 gather critical=biofilter(37%) energy=99
t=7698 A0 gather critical=biofilter(37%) energy=98
t=7891 A1 gather critical=thermal(35%) energy=100
t=7936 A1 gather critical=thermal(35%) energy=99
t=7981 A1 gather critical=thermal(34%) energy=99
t=8007 A1 gather critical=thermal(34%) energy=98
t=8074 A0 noop critical=thermal(33%) energy=91
t=8105 A0 process critical=thermal(33%) energy=95
t=8171 A0 deposit critical=thermal(32%) energy=100
t=8201 A0 process critical=thermal(32%) energy=100
t=8235 A0 deposit critical=thermal(32%) energy=100
t=8261 A0 process critical=thermal(31%) energy=100
t=8306 A0 deposit critical=thermal(31%) energy=100
t=8346 A0 process critical=thermal(31%) energy=100
t=8380 A1 noop critical=thermal(30%) energy=91
t=8398 A0 deposit critical=thermal(30%) energy=100
t=8410 A1 process critical=thermal(30%) energy=95
t=8452 A1 deposit critical=thermal(29%) energy=100
t=8475 A1 process critical=thermal(35%) energy=100
t=8512 A1 deposit critical=thermal(35%) energy=100
t=8534 A1 process critical=power(38%) energy=100
t=8565 A1 deposit critical=power(38%) energy=100
t=8594 A1 process critical=power(37%) energy=100
t=8603 A0 gather critical=power(37%) energy=100
t=8634 A1 deposit critical=power(36%) energy=100
t=8656 A0 gather critical=power(36%) energy=99
t=8703 A0 gather critical=power(35%) energy=98
t=8742 A0 gather critical=power(35%) energy=97
t=8890 A1 gather critical=power(32%) energy=100
t=8926 A1 gather critical=power(32%) energy=100
t=8959 A1 gather critical=power(31%) energy=99
t=8984 A0 noop critical=power(31%) energy=91
t=8991 A1 gather critical=power(31%) energy=99
t=8999 A0 process critical=power(30%) energy=93
t=9033 A0 deposit critical=power(30%) energy=98
t=9066 A0 process critical=power(29%) energy=100
t=9115 A0 deposit critical=power(29%) energy=100
t=9149 A0 process critical=power(28%) energy=100
t=9194 A0 deposit critical=power(27%) energy=100
t=9209 A0 process critical=power(27%) energy=100
t=9247 A1 noop critical=power(26%) energy=90
t=9291 A0 deposit critical=power(26%) energy=100
t=9301 A1 process critical=power(25%) energy=98
t=9340 A1 deposit critical=power(25%) energy=100
t=9366 A1 process critical=power(30%) energy=100
t=9428 A1 deposit critical=power(29%) energy=100
t=9441 A1 process critical=power(31%) energy=100
t=9473 A1 deposit critical=power(31%) energy=100
t=9494 A1 process critical=power(32%) energy=100
t=9513 A0 gather critical=power(32%) energy=100
t=9527 A1 deposit critical=power(32%) energy=100
t=9585 A0 gather critical=power(33%) energy=100
t=9614 A0 gather critical=power(32%) energy=99
t=9644 A0 gather critical=power(32%) energy=99
t=9758 A1 gather critical=power(30%) energy=100
t=9780 A1 gather critical=power(30%) energy=100
t=9804 A1 gather critical=power(29%) energy=99
t=9848 A1 gather critical=power(28%) energy=99
t=9927 A0 noop critical=power(27%) energy=93
t=9948 A0 process critical=power(27%) energy=96
t=9998 A0 deposit critical=power(26%) energy=100
t=10022 A0 process critical=power(28%) energy=100
t=10066 A0 deposit critical=power(27%) energy=100
t=10111 A1 noop critical=power(28%) energy=93
t=10134 A0 process critical=power(28%) energy=100
t=10146 A1 process critical=power(28%) energy=98
t=10167 A0 deposit critical=power(27%) energy=100
t=10178 A0 process critical=power(29%) energy=100
t=10210 A1 deposit critical=power(29%) energy=100
t=10232 A0 deposit critical=power(30%) energy=100
t=10260 A1 process critical=power(32%) energy=100
t=10293 A1 deposit critical=power(31%) energy=100
t=10318 A1 process critical=power(33%) energy=100
t=10362 A1 deposit critical=power(32%) energy=100
t=10399 A1 process critical=power(33%) energy=100
t=10438 A1 deposit critical=power(33%) energy=100
t=10479 A0 gather critical=power(34%) energy=100
t=10498 A0 gather critical=power(34%) energy=100
t=10524 A0 gather critical=power(33%) energy=99
t=10543 A0 gather critical=power(33%) energy=99
t=10642 A1 gather critical=power(31%) energy=100
t=10682 A1 gather critical=power(31%) energy=100
t=10700 A1 gather critical=power(31%) energy=99
t=10717 A1 gather critical=power(30%) energy=99
t=10796 A0 noop critical=power(29%) energy=91
t=10822 A0 process critical=power(29%) energy=94
t=10861 A0 deposit critical=power(28%) energy=100
t=10889 A0 process critical=power(31%) energy=100
t=10932 A0 deposit critical=power(31%) energy=100
t=10965 A0 process critical=power(32%) energy=100
t=10987 A1 noop critical=power(32%) energy=92
t=11013 A1 process critical=power(31%) energy=96
t=11065 A0 deposit critical=power(31%) energy=100
t=11097 A1 deposit critical=power(32%) energy=100
t=11125 A0 process critical=power(34%) energy=100
t=11142 A1 process critical=power(33%) energy=100
t=11171 A0 deposit critical=power(33%) energy=100
t=11204 A1 deposit critical=power(34%) energy=100
t=11226 A1 process critical=thermal(36%) energy=100
t=11263 A1 deposit critical=power(35%) energy=100
t=11284 A1 process critical=thermal(35%) energy=100
t=11327 A1 deposit critical=thermal(35%) energy=100
t=11398 A0 gather critical=thermal(34%) energy=100
t=11420 A0 gather critical=thermal(34%) energy=100
t=11446 A0 gather critical=thermal(34%) energy=99
t=11480 A0 gather critical=thermal(33%) energy=99
t=11535 A1 gather critical=thermal(33%) energy=100
t=11553 A1 gather critical=thermal(32%) energy=99
t=11582 A1 gather critical=thermal(32%) energy=98
t=11601 A1 gather critical=thermal(32%) energy=97
t=11751 A0 noop critical=thermal(31%) energy=93
t=11770 A0 process critical=thermal(30%) energy=95
t=11810 A0 deposit critical=thermal(30%) energy=100
t=11846 A1 noop critical=thermal(30%) energy=91
t=11851 A0 process critical=thermal(30%) energy=100
t=11874 A1 process critical=thermal(29%) energy=95
t=11898 A0 deposit critical=thermal(29%) energy=100
t=11915 A0 process critical=thermal(29%) energy=100
t=11950 A1 deposit critical=thermal(29%) energy=100
t=11968 A0 deposit critical=thermal(32%) energy=100
t=12000 A1 process critical=thermal(32%) energy=100
t=12023 A0 process critical=thermal(32%) energy=100
t=12051 A1 deposit critical=thermal(32%) energy=100
t=12060 A1 process critical=biofilter(33%) energy=100
t=12083 A0 deposit critical=biofilter(32%) energy=100
t=12119 A1 deposit critical=biofilter(32%) energy=100
t=12157 A1 process critical=biofilter(32%) energy=100
t=12203 A1 deposit critical=biofilter(32%) energy=100
t=12369 A0 gather critical=biofilter(31%) energy=100
t=12408 A0 gather critical=power(31%) energy=99
t=12430 A0 gather critical=power(30%) energy=99
t=12447 A0 gather critical=power(30%) energy=98
t=12527 A1 gather critical=power(29%) energy=100
t=12543 A1 gather critical=power(28%) energy=99
t=12561 A1 gather critical=power(28%) energy=99
t=12580 A1 gather critical=power(28%) energy=98
t=12850 A0 noop critical=power(23%) energy=92
t=12880 A0 process critical=power(23%) energy=97
t=12928 A0 deposit critical=power(22%) energy=100
t=12930 A0 process critical=power(22%) energy=100
t=12965 A1 noop critical=power(21%) energy=91
t=12972 A0 deposit critical=power(21%) energy=100
t=12994 A1 process critical=power(21%) energy=95
t=13008 A0 process critical=power(21%) energy=100
t=13051 A1 deposit critical=power(20%) energy=100
t=13077 A0 deposit critical=power(20%) energy=100
t=13097 A1 process critical=power(19%) energy=100
t=13124 A0 process critical=power(19%) energy=100
t=13156 A1 deposit critical=power(18%) energy=100
t=13177 A0 deposit critical=power(18%) energy=100
t=13203 A1 process critical=power(17%) energy=100
t=13250 A1 deposit critical=power(17%) energy=100
t=13270 A1 process critical=power(16%) energy=100
t=13318 A1 deposit critical=power(16%) energy=100
t=13422 A0 gather critical=power(14%) energy=100
t=13443 A0 gather critical=power(14%) energy=100
t=13460 A0 gather critical=power(13%) energy=99
t=13498 A0 gather critical=power(13%) energy=99
t=13528 A1 gather critical=power(12%) energy=100
t=13559 A1 gather critical=power(12%) energy=100
t=13590 A1 gather critical=power(11%) energy=99
t=13609 A1 gather critical=power(11%) energy=99
t=13777 A0 noop critical=power(8%) energy=92
t=13813 A0 process critical=power(7%) energy=97
t=13872 A1 noop critical=power(7%) energy=92
t=13898 A0 deposit critical=power(6%) energy=100
t=13911 A1 process critical=power(12%) energy=98
t=13930 A0 process critical=power(12%) energy=100
t=13945 A1 deposit critical=power(11%) energy=100
t=13972 A1 process critical=power(13%) energy=100
t=14015 A0 deposit critical=power(12%) energy=100
t=14031 A1 deposit critical=power(16%) energy=100
t=14048 A0 process critical=power(18%) energy=100
t=14075 A1 process critical=power(17%) energy=100
t=14096 A0 deposit critical=power(17%) energy=100
t=14108 A0 process critical=power(19%) energy=100
t=14127 A1 deposit critical=power(18%) energy=100
t=14146 A1 process critical=power(20%) energy=100
t=14163 A0 deposit critical=power(20%) energy=100
t=14217 A1 deposit critical=power(21%) energy=100
t=14399 A0 gather critical=power(20%) energy=100
t=14438 A0 gather critical=power(19%) energy=100
t=14469 A1 gather critical=power(19%) energy=100
t=14487 A0 gather critical=power(18%) energy=99
t=14506 A1 gather critical=power(18%) energy=100
t=14530 A0 gather critical=power(18%) energy=99
t=14542 A1 gather critical=power(18%) energy=99
t=14585 A1 gather critical=power(17%) energy=99
t=14792 A0 noop critical=power(13%) energy=91
t=14810 A0 process critical=power(13%) energy=94
t=14867 A1 noop critical=power(12%) energy=94
t=14883 A0 deposit critical=power(12%) energy=100
t=14899 A1 process critical=power(16%) energy=99
t=14920 A0 process critical=power(15%) energy=100
t=14936 A1 deposit critical=power(15%) energy=100
t=14959 A1 process critical=power(17%) energy=100
t=14969 A0 deposit critical=power(17%) energy=100
t=14990 A0 process critical=power(18%) energy=100
t=15020 A1 deposit critical=power(18%) energy=100
t=15052 A0 deposit critical=power(19%) energy=100
t=15070 A1 process critical=power(21%) energy=100
t=15086 A0 process critical=power(21%) energy=100
t=15126 A1 deposit critical=power(20%) energy=100
t=15127 A0 deposit critical=power(22%) energy=100
t=15150 A1 process critical=biofilter(22%) energy=100
t=15196 A1 deposit critical=biofilter(22%) energy=100
t=15441 A0 gather critical=power(21%) energy=100
t=15461 A0 gather critical=power(20%) energy=99
t=15510 A1 gather critical=power(20%) energy=100
t=15532 A0 gather critical=power(19%) energy=99
t=15568 A1 gather critical=power(19%) energy=99
t=15591 A0 gather critical=power(18%) energy=98
t=15630 A1 gather critical=power(18%) energy=99
t=15657 A1 gather critical=power(17%) energy=98
t=16026 A0 noop critical=power(11%) energy=95
t=16053 A1 noop critical=power(11%) energy=94
t=16064 A0 process critical=power(11%) energy=100
t=16078 A1 process critical=power(10%) energy=98
t=16109 A0 deposit critical=power(10%) energy=100
t=16125 A1 deposit critical=power(10%) energy=100
t=16153 A0 process critical=power(9%) energy=100
t=16175 A1 process critical=power(9%) energy=100
t=16199 A0 deposit critical=power(8%) energy=100
t=16226 A0 process critical=power(8%) energy=100
t=16239 A1 deposit critical=power(8%) energy=100
t=16261 A1 process critical=power(7%) energy=100
t=16284 A0 deposit critical=power(7%) energy=100
t=16316 A0 process critical=power(6%) energy=100
t=16323 A1 deposit critical=power(6%) energy=100
t=16341 A1 process critical=power(6%) energy=100
t=16359 A0 deposit critical=power(6%) energy=100
t=16416 A1 deposit critical=power(5%) energy=100
t=16587 A0 gather critical=power(2%) energy=100
t=16628 A0 gather critical=power(1%) energy=100
t=16657 A1 gather critical=power(1%) energy=100
t=16670 A0 gather critical=power(1%) energy=99
t=16688 A1 gather critical=power(0%) energy=100
t=16698 A0 gather critical=power(0%) energy=99
t=16710 A1 gather critical=power(0%) energy=99
t=16778 A1 gather critical=power(0%) energy=99
t=16974 A0 noop critical=power(0%) energy=92
t=17013 A0 process critical=power(0%) energy=97
t=17059 A1 noop critical=power(0%) energy=96
t=17083 A1 process critical=power(0%) energy=99
t=17158 A0 deposit critical=power(0%) energy=100
t=17190 A1 deposit critical=power(5%) energy=100
t=17195 A0 process critical=power(7%) energy=100
t=17226 A1 process critical=power(7%) energy=100
t=17237 A0 deposit critical=power(7%) energy=100
t=17268 A0 process critical=power(10%) energy=100
t=17300 A1 deposit critical=power(10%) energy=100
t=17332 A0 deposit critical=power(11%) energy=100
t=17361 A1 process critical=biofilter(12%) energy=100
t=17383 A0 process critical=biofilter(12%) energy=100
t=17393 A1 deposit critical=biofilter(12%) energy=100
t=17408 A1 process critical=biofilter(12%) energy=100
t=17439 A0 deposit critical=biofilter(12%) energy=100
t=17454 A1 deposit critical=biofilter(12%) energy=100
t=17743 A0 gather critical=biofilter(10%) energy=100
t=17769 A1 gather critical=biofilter(10%) energy=100
t=17791 A0 gather critical=biofilter(10%) energy=99
t=17811 A1 gather critical=biofilter(10%) energy=99
t=17836 A0 gather critical=biofilter(10%) energy=99
t=17861 A1 gather critical=biofilter(10%) energy=99
t=17885 A0 gather critical=biofilter(10%) energy=98
t=17917 A1 gather critical=power(10%) energy=98
