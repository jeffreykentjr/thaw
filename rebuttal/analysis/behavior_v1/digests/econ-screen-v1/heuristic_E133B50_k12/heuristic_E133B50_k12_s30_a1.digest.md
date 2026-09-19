## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k12/s30_a1 controller=heuristic condition=heuristic_E133B50_k12 config=econ_m133_b50_1x arm=k12 K=12 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=28.05 cv=1.56 dispatches=642 log_steps=548 deposits(bin)=164
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9137 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=9 B=15 (OBS t=2000) I=100.0
t=3600 20% T=40 P=20 B=28 (OBS t=3507) I=100.0
t=5400 30% T=30 P=28 B=39 (OBS t=5508) I=100.0
t=7200 40% T=32 P=29 B=36 (OBS t=7005) I=100.0
t=9000 50% T=30 P=27 B=31 (OBS t=9011) I=100.0
t=10800 60% T=28 P=25 B=27 (OBS t=11013) I=100.0
t=12600 70% T=24 P=24 B=23 (OBS t=12502) I=100.0
t=14400 80% T=29 P=19 B=19 (OBS t=14507) I=100.0
t=16200 90% T=34 P=16 B=23 (OBS t=16009) I=100.0
t=18000 100% T=24 P=15 B=19 (OBS t=18009) I=100.0
t=1506 power first <= 25% (controller critical= readout)
t=3236 biofilter first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-758 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 71t in 2 spans
t=758-1707 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 30t in 1 spans
t=1707-2474 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 56t in 2 spans
t=2474-3488 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 57t in 2 spans
t=3488-4276 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 62t in 2 spans
t=4276-5251 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 91t in 3 spans
t=5251-6004 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 27t in 1 spans
t=6004-6675 A0.C8 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 139t in 3 spans
t=6675-7482 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 125t in 3 spans
t=7482-8158 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 40t in 1 spans
t=8158-8698 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 50t in 1 spans
t=8698-9444 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 75t in 2 spans
t=9444-9892 A0.C13 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 30t in 1 spans
t=9892-10635 A0.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 73t in 2 spans
t=10635-11429 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 57t in 2 spans
t=11429-12178 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12178-12790 A0.C17 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 58t in 2 spans
t=12790-13429 A0.C18 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 55t in 2 spans
t=13429-14048 A0.C19 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 48t in 1 spans
t=14048-14801 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 30t in 1 spans
t=14801-15800 A0.C21 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 47t in 1 spans
t=15800-16302 A0.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16302-16960 A0.C23 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 25t in 1 spans
t=16960-17702 A0.C24 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 52t in 2 spans
t=17702-18001 A0.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 ?t
t=0-18000 A0 SUMMARY cycles=25 gathers/trip={1: 4, 2: 2, 3: 3, 4: 16} zone_lanes={'T': 19, 'B/T': 16, 'P': 46} mean_cycle=719t idle=1298t (7.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 81, 'noop': 24, 'process': 80, 'deposit': 80}
t=28-784 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 117t in 3 spans
t=784-1723 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 26t in 1 spans
t=1723-2496 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 89t in 3 spans
t=2496-3507 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 67t in 2 spans
t=3507-4299 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 123t in 4 spans
t=4299-5283 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 66t in 2 spans
t=5283-6019 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 29t in 1 spans
t=6019-6758 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 135t in 3 spans
t=6758-7532 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 62t in 2 spans
t=7532-8189 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=8189-8771 A1.C11 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 28t in 1 spans
t=8771-9531 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 94t in 3 spans
t=9531-10183 A1.C13 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 78t in 2 spans
t=10183-10989 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 81t in 2 spans
t=10989-11767 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 93t in 3 spans
t=11767-12487 A1.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=12487-13463 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 96t in 2 spans
t=13463-14221 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 59t in 2 spans
t=14221-15256 A1.C19 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 123t in 3 spans
t=15256-15919 A1.C20 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=15919-16664 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 32t in 1 spans
t=16664-17455 A1.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=17455-18001 A1.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x1
t=0-18000 A1 SUMMARY cycles=23 gathers/trip={2: 1, 3: 2, 4: 20} zone_lanes={'T': 19, 'B/T': 20, 'P': 49} mean_cycle=781t idle=1398t (7.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 88, 'noop': 24, 'process': 85, 'deposit': 84}

## E. EVENT LOG
t=0 E.1 warn: 8 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18001 E.2 end of metrics log outcome=win
t=17608-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17608 A0 deposit critical=power(33%) energy=100
t=17626 A0 process critical=power(35%) energy=100
t=17648 A1 gather critical=power(35%) energy=100
t=17663 A0 deposit critical=power(34%) energy=100
t=17677 A1 gather critical=power(36%) energy=100
t=17700 A1 gather critical=power(36%) energy=99
t=17725 A1 gather critical=power(35%) energy=99
t=17873 A0 gather critical=power(33%) energy=100
t=17968 A1 noop critical=power(31%) energy=90
t=17982 A1 process critical=power(31%) energy=92

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=60 {'gather': 23, 'noop': 6, 'process': 16, 'deposit': 15} bin_action_starts=49 | per-agent A0:29 A1:31
t=7200-9000 log_steps=60 {'deposit': 19, 'process': 18, 'noop': 5, 'gather': 18} bin_action_starts=47 | per-agent A0:28 A1:32
t=9000-10800 log_steps=54 {'gather': 13, 'noop': 6, 'process': 18, 'deposit': 17} bin_action_starts=41 | per-agent A0:26 A1:28
t=10800-12600 log_steps=61 {'gather': 19, 'deposit': 19, 'process': 18, 'noop': 5} bin_action_starts=47 | per-agent A0:30 A1:31
t=12600-14400 log_steps=50 {'process': 15, 'deposit': 15, 'gather': 16, 'noop': 4} bin_action_starts=41 | per-agent A0:24 A1:26
t=14400-16200 log_steps=50 {'gather': 16, 'noop': 4, 'process': 15, 'deposit': 15} bin_action_starts=40 | per-agent A0:23 A1:27
t=16200-18000 log_steps=55 {'noop': 6, 'process': 17, 'deposit': 16, 'gather': 16} bin_action_starts=43 | per-agent A0:27 A1:28
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 5000:2 6000:1 7000:1 8000:1 9000:3 10000:1 11000:1 12000:2 14000:5 15000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 27/169

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=8 A1 move_to critical=thermal(40%) energy=100
t=167 A0 gather critical=thermal(38%) energy=100
t=178 A1 gather critical=thermal(38%) energy=100
t=190 A0 gather critical=thermal(38%) energy=99
t=204 A1 gather critical=thermal(38%) energy=99
t=222 A0 gather critical=thermal(38%) energy=98
t=244 A1 gather critical=thermal(38%) energy=98
t=245 A0 gather critical=thermal(38%) energy=97
t=270 A1 gather critical=thermal(37%) energy=97
t=486 A0 noop critical=thermal(35%) energy=92
t=494 A1 noop critical=thermal(35%) energy=92
t=515 A0 process critical=thermal(35%) energy=96
t=519 A1 process critical=thermal(35%) energy=95
t=546 A0 deposit critical=thermal(35%) energy=100
t=565 A0 process critical=biofilter(37%) energy=100
t=580 A1 deposit critical=biofilter(37%) energy=100
t=600 A1 process critical=biofilter(37%) energy=100
t=601 A0 deposit critical=biofilter(37%) energy=100
t=612 A0 process critical=biofilter(37%) energy=100
t=631 A1 deposit critical=biofilter(37%) energy=100
t=641 A1 process critical=biofilter(37%) energy=100
t=666 A0 deposit critical=biofilter(37%) energy=100
t=684 A0 process critical=biofilter(37%) energy=100
t=702 A1 deposit critical=biofilter(37%) energy=100
t=712 A1 process critical=biofilter(37%) energy=100
t=726 A0 deposit critical=biofilter(37%) energy=100
t=755 A1 deposit critical=biofilter(37%) energy=100
t=1021 A0 gather critical=power(33%) energy=100
t=1037 A1 gather critical=power(33%) energy=100
t=1056 A0 gather critical=power(33%) energy=99
t=1070 A1 gather critical=power(32%) energy=99
t=1082 A0 gather critical=power(32%) energy=99
t=1100 A1 gather critical=power(32%) energy=99
t=1114 A0 gather critical=power(32%) energy=98
t=1118 A1 gather critical=power(32%) energy=98
t=1491 A0 noop critical=power(26%) energy=91
t=1493 A0 process critical=power(26%) energy=91
t=1506 A1 noop critical=power(25%) energy=91
t=1515 A1 process critical=power(25%) energy=92
t=1525 A0 deposit critical=power(25%) energy=95
t=1537 A0 process critical=power(25%) energy=97
t=1556 A1 deposit critical=power(24%) energy=98
t=1571 A1 process critical=power(24%) energy=100
t=1585 A0 deposit critical=power(24%) energy=100
t=1597 A0 process critical=power(24%) energy=100
t=1606 A1 deposit critical=power(24%) energy=100
t=1621 A1 process critical=power(23%) energy=100
t=1635 A0 deposit critical=power(23%) energy=100
t=1646 A0 process critical=power(23%) energy=100
t=1658 A1 deposit critical=power(23%) energy=100
t=1667 A1 process critical=power(23%) energy=100
t=1685 A0 deposit critical=power(22%) energy=100
t=1698 A1 deposit critical=power(22%) energy=100
t=1878 A0 gather critical=power(19%) energy=100
t=1909 A1 gather critical=power(19%) energy=100
t=1917 A0 gather critical=power(19%) energy=100
t=1932 A1 gather critical=power(18%) energy=100
t=1949 A0 gather critical=power(18%) energy=99
t=1951 A1 gather critical=power(18%) energy=99
t=1972 A0 gather critical=power(18%) energy=99
t=1984 A1 gather critical=power(17%) energy=99
t=2230 A0 noop critical=power(13%) energy=91
t=2244 A1 noop critical=power(13%) energy=91
t=2249 A0 process critical=power(13%) energy=94
t=2259 A1 process critical=power(13%) energy=93
t=2283 A0 deposit critical=power(13%) energy=98
t=2291 A0 process critical=power(18%) energy=99
t=2303 A1 deposit critical=power(18%) energy=99
t=2315 A1 process critical=power(24%) energy=100
t=2334 A0 deposit critical=power(24%) energy=100
t=2351 A0 process critical=biofilter(29%) energy=100
t=2361 A1 deposit critical=biofilter(29%) energy=100
t=2381 A1 process critical=biofilter(29%) energy=100
t=2391 A0 deposit critical=biofilter(29%) energy=100
t=2398 A0 process critical=biofilter(29%) energy=100
t=2415 A1 deposit critical=biofilter(29%) energy=100
t=2438 A1 process critical=biofilter(29%) energy=100
t=2453 A0 deposit critical=biofilter(29%) energy=100
t=2471 A1 deposit critical=biofilter(29%) energy=100
t=2727 A0 gather critical=biofilter(27%) energy=100
t=2754 A1 gather critical=biofilter(27%) energy=100
t=2765 A0 gather critical=biofilter(27%) energy=99
t=2777 A1 gather critical=biofilter(27%) energy=99
t=2794 A0 gather critical=biofilter(27%) energy=99
t=2815 A1 gather critical=biofilter(27%) energy=99
t=2828 A0 gather critical=biofilter(27%) energy=98
t=2844 A1 gather critical=biofilter(27%) energy=98
t=3236 A0 noop critical=biofilter(25%) energy=94
t=3243 A1 noop critical=biofilter(25%) energy=92
t=3263 A0 process critical=biofilter(25%) energy=98
t=3276 A1 process critical=biofilter(25%) energy=97
t=3303 A0 deposit critical=biofilter(25%) energy=100
t=3311 A0 process critical=biofilter(29%) energy=100
t=3321 A1 deposit critical=biofilter(29%) energy=100
t=3328 A1 process critical=biofilter(33%) energy=100
t=3348 A0 deposit critical=biofilter(33%) energy=100
t=3355 A0 process critical=biofilter(37%) energy=100
t=3375 A1 deposit critical=biofilter(36%) energy=100
t=3392 A1 process critical=biofilter(40%) energy=100
t=3398 A0 deposit critical=biofilter(40%) energy=100
t=3408 A0 process critical=power(42%) energy=100
t=3427 A1 deposit critical=power(42%) energy=100
t=3440 A1 process critical=power(42%) energy=100
t=3450 A0 deposit critical=power(41%) energy=100
t=3475 A1 deposit critical=power(41%) energy=100
t=3665 A0 gather critical=power(38%) energy=100
t=3688 A1 gather critical=power(38%) energy=100
t=3701 A0 gather critical=power(37%) energy=100
t=3711 A1 gather critical=power(37%) energy=100
t=3724 A0 gather critical=power(37%) energy=99
t=3737 A1 gather critical=power(37%) energy=99
t=3742 A0 gather critical=power(37%) energy=99
t=3755 A1 gather critical=power(36%) energy=99
t=4008 A0 noop critical=power(32%) energy=92
t=4018 A1 noop critical=power(32%) energy=91
t=4032 A0 process critical=power(32%) energy=95
t=4036 A1 process critical=power(32%) energy=94
t=4074 A0 deposit critical=power(31%) energy=100
t=4076 A1 deposit critical=power(37%) energy=99
t=4082 A0 process critical=power(43%) energy=100
t=4096 A1 process critical=power(43%) energy=100
t=4131 A0 deposit critical=power(42%) energy=100
t=4137 A1 deposit critical=power(48%) energy=100
t=4149 A0 process critical=biofilter(53%) energy=100
t=4162 A1 process critical=biofilter(53%) energy=100
t=4189 A0 deposit critical=biofilter(53%) energy=100
t=4201 A0 process critical=biofilter(53%) energy=100
t=4209 A1 deposit critical=biofilter(53%) energy=100
t=4221 A1 process critical=biofilter(53%) energy=100
t=4242 A0 deposit critical=biofilter(52%) energy=100
t=4261 A1 deposit critical=biofilter(52%) energy=100
t=4526 A0 gather critical=biofilter(51%) energy=100
t=4544 A0 gather critical=biofilter(51%) energy=99
t=4559 A1 gather critical=biofilter(51%) energy=100
t=4573 A0 gather critical=biofilter(51%) energy=99
t=4593 A1 gather critical=biofilter(51%) energy=99
t=4610 A0 gather critical=biofilter(51%) energy=98
t=4622 A1 gather critical=biofilter(51%) energy=99
t=4647 A1 gather critical=biofilter(51%) energy=98
t=4986 A0 noop critical=biofilter(49%) energy=91
t=4999 A0 process critical=biofilter(49%) energy=93
t=5023 A1 noop critical=biofilter(49%) energy=91
t=5043 A1 process critical=biofilter(49%) energy=93
t=5054 A0 deposit critical=biofilter(49%) energy=100
t=5061 A0 process critical=biofilter(53%) energy=100
t=5075 A1 deposit critical=biofilter(53%) energy=98
t=5087 A1 process critical=biofilter(57%) energy=99
t=5101 A0 deposit critical=biofilter(57%) energy=100
t=5112 A0 process critical=biofilter(60%) energy=100
t=5124 A1 deposit critical=biofilter(60%) energy=100
t=5137 A1 process critical=power(62%) energy=100
t=5156 A0 deposit critical=power(61%) energy=100
t=5173 A0 process critical=power(61%) energy=100
t=5179 A1 deposit critical=power(61%) energy=100
t=5198 A1 process critical=power(61%) energy=100
t=5211 A0 deposit critical=power(61%) energy=100
t=5239 A1 deposit critical=power(60%) energy=100
t=5432 A0 gather critical=power(57%) energy=100
t=5459 A1 gather critical=power(56%) energy=100
t=5467 A0 gather critical=power(56%) energy=100
t=5488 A1 gather critical=power(56%) energy=100
t=5508 A0 gather critical=power(56%) energy=99
t=5514 A1 gather critical=power(56%) energy=99
t=5535 A0 gather critical=power(55%) energy=99
t=5544 A1 gather critical=power(55%) energy=99
t=5786 A0 noop critical=power(51%) energy=91
t=5790 A0 process critical=power(51%) energy=92
t=5794 A1 noop critical=power(51%) energy=90
t=5804 A1 process critical=power(51%) energy=92
t=5828 A0 deposit critical=power(50%) energy=97
t=5829 A0 process critical=power(56%) energy=97
t=5840 A1 deposit critical=power(56%) energy=97
t=5863 A1 process critical=thermal(57%) energy=100
t=5873 A0 deposit critical=thermal(57%) energy=100
t=5886 A0 process critical=thermal(57%) energy=100
t=5894 A1 deposit critical=thermal(57%) energy=100
t=5900 A1 process critical=thermal(57%) energy=100
t=5926 A0 deposit critical=thermal(57%) energy=100
t=5937 A0 process critical=thermal(57%) energy=100
t=5941 A1 deposit critical=thermal(57%) energy=100
t=5945 A1 process critical=thermal(57%) energy=100
t=5972 A0 deposit critical=thermal(56%) energy=100
t=5996 A1 deposit critical=thermal(56%) energy=100
t=6153 A0 gather critical=thermal(54%) energy=100
t=6170 A1 gather critical=thermal(54%) energy=100
t=6176 A0 gather critical=thermal(54%) energy=99
t=6190 A1 gather critical=thermal(54%) energy=99
t=6205 A0 gather critical=thermal(54%) energy=98
t=6210 A1 gather critical=thermal(54%) energy=98
t=6232 A1 gather critical=thermal(54%) energy=97
t=6425 A0 noop critical=thermal(52%) energy=92
t=6426 A0 process critical=thermal(52%) energy=93
t=6455 A1 noop critical=thermal(51%) energy=91
t=6466 A1 process critical=thermal(51%) energy=93
t=6479 A0 deposit critical=thermal(51%) energy=100
t=6493 A0 process critical=thermal(55%) energy=100
t=6509 A1 deposit critical=thermal(55%) energy=99
t=6532 A1 process critical=thermal(59%) energy=100
t=6549 A0 deposit critical=thermal(59%) energy=100
t=6575 A0 process critical=thermal(60%) energy=100
t=6595 A1 deposit critical=thermal(60%) energy=100
t=6608 A1 process critical=thermal(62%) energy=100
t=6624 A0 deposit critical=thermal(62%) energy=100
t=6674 A1 deposit critical=power(63%) energy=100
t=6691 A1 process critical=power(62%) energy=100
t=6734 A1 deposit critical=power(62%) energy=100
t=6854 A0 gather critical=power(60%) energy=100
t=6883 A0 gather critical=power(59%) energy=100
t=6903 A0 gather critical=power(59%) energy=99
t=6921 A0 gather critical=power(58%) energy=99
t=6937 A1 noop critical=power(58%) energy=100
t=6965 A1 gather critical=power(58%) energy=100
t=6986 A1 gather critical=power(57%) energy=100
t=7005 A1 gather critical=power(57%) energy=99
t=7033 A1 gather critical=power(57%) energy=99
t=7186 A0 noop critical=power(54%) energy=92
t=7197 A0 process critical=power(54%) energy=94
t=7230 A0 deposit critical=power(53%) energy=98
t=7247 A0 process critical=power(59%) energy=100
t=7289 A1 noop critical=power(58%) energy=92
t=7312 A0 deposit critical=power(58%) energy=100
t=7323 A1 process critical=power(60%) energy=97
t=7325 A0 process critical=power(60%) energy=100
t=7356 A1 deposit critical=power(59%) energy=100
t=7362 A0 deposit critical=thermal(60%) energy=100
t=7367 A1 process critical=thermal(60%) energy=100
t=7384 A0 process critical=thermal(60%) energy=100
t=7411 A1 deposit critical=thermal(60%) energy=100
t=7425 A1 process critical=thermal(60%) energy=100
t=7439 A0 deposit critical=thermal(60%) energy=100
t=7470 A1 deposit critical=thermal(59%) energy=100
t=7475 A1 process critical=thermal(59%) energy=100
t=7507 A1 deposit critical=thermal(59%) energy=100
t=7624 A0 gather critical=thermal(58%) energy=100
t=7641 A0 gather critical=thermal(58%) energy=99
t=7675 A1 gather critical=thermal(57%) energy=100
t=7676 A0 gather critical=thermal(57%) energy=98
t=7696 A1 gather critical=thermal(57%) energy=99
t=7708 A0 gather critical=thermal(57%) energy=97
t=7714 A1 gather critical=thermal(57%) energy=98
t=7743 A1 gather critical=thermal(57%) energy=97
t=7921 A0 noop critical=thermal(55%) energy=90
t=7937 A0 process critical=thermal(55%) energy=93
t=7966 A1 noop critical=thermal(54%) energy=90
t=7978 A1 process critical=thermal(54%) energy=92
t=7994 A0 deposit critical=thermal(54%) energy=100
t=8007 A0 process critical=thermal(56%) energy=100
t=8013 A1 deposit critical=thermal(56%) energy=97
t=8021 A1 process critical=thermal(58%) energy=98
t=8039 A0 deposit critical=thermal(58%) energy=100
t=8049 A0 process critical=thermal(60%) energy=100
t=8057 A1 deposit critical=thermal(59%) energy=100
t=8069 A1 process critical=power(60%) energy=100
t=8081 A0 deposit critical=power(59%) energy=100
t=8091 A0 process critical=power(59%) energy=100
t=8114 A1 deposit critical=power(59%) energy=100
t=8120 A1 process critical=power(59%) energy=100
t=8132 A0 deposit critical=power(59%) energy=100
t=8158 A1 deposit critical=power(58%) energy=100
t=8339 A0 gather critical=power(55%) energy=100
t=8363 A1 gather critical=power(55%) energy=100
t=8383 A1 gather critical=power(55%) energy=100
t=8583 A0 noop critical=power(51%) energy=92
t=8598 A0 process critical=power(51%) energy=94
t=8636 A1 noop critical=power(50%) energy=93
t=8655 A0 deposit critical=power(50%) energy=100
t=8664 A1 process critical=power(56%) energy=97
t=8696 A1 deposit critical=power(55%) energy=100
t=8707 A1 process critical=power(57%) energy=100
t=8740 A1 deposit critical=power(57%) energy=100
t=8869 A0 gather critical=power(57%) energy=100
t=8891 A0 gather critical=power(56%) energy=100
t=8919 A0 gather critical=power(56%) energy=99
t=8936 A0 gather critical=power(55%) energy=99
t=8946 A1 gather critical=power(55%) energy=100
t=8969 A1 gather critical=power(55%) energy=100
t=8992 A1 gather critical=power(55%) energy=99
t=9011 A1 gather critical=power(54%) energy=99
t=9185 A0 noop critical=power(51%) energy=91
t=9191 A0 process critical=power(51%) energy=92
t=9229 A0 deposit critical=power(51%) energy=97
t=9239 A0 process critical=power(52%) energy=98
t=9260 A1 noop critical=power(52%) energy=91
t=9275 A1 process critical=power(52%) energy=93
t=9284 A0 deposit critical=power(52%) energy=100
t=9296 A0 process critical=power(54%) energy=100
t=9325 A1 deposit critical=power(53%) energy=100
t=9338 A1 process critical=power(55%) energy=100
t=9360 A0 deposit critical=power(54%) energy=100
t=9374 A0 process critical=thermal(56%) energy=100
t=9397 A1 deposit critical=power(56%) energy=100
t=9402 A1 process critical=thermal(56%) energy=100
t=9413 A0 deposit critical=thermal(56%) energy=100
t=9436 A1 deposit critical=thermal(56%) energy=100
t=9454 A1 process critical=thermal(55%) energy=100
t=9497 A1 deposit critical=thermal(55%) energy=100
t=9599 A0 gather critical=thermal(54%) energy=100
t=9687 A1 gather critical=thermal(53%) energy=100
t=9714 A1 gather critical=thermal(53%) energy=99
t=9742 A1 gather critical=thermal(53%) energy=98
t=9793 A0 noop critical=thermal(52%) energy=90
t=9812 A0 process critical=thermal(52%) energy=93
t=9856 A0 deposit critical=thermal(51%) energy=99
t=9958 A1 noop critical=thermal(52%) energy=92
t=9975 A1 process critical=thermal(52%) energy=94
t=10017 A1 deposit critical=thermal(52%) energy=100
t=10025 A1 process critical=power(54%) energy=100
t=10036 A0 gather critical=power(53%) energy=100
t=10066 A1 deposit critical=power(53%) energy=100
t=10090 A0 gather critical=power(53%) energy=99
t=10100 A1 process critical=power(52%) energy=100
t=10109 A0 gather critical=power(52%) energy=98
t=10133 A1 deposit critical=power(52%) energy=100
t=10145 A0 gather critical=power(52%) energy=97
t=10359 A1 gather critical=power(48%) energy=100
t=10385 A0 noop critical=power(48%) energy=93
t=10404 A1 gather critical=power(47%) energy=100
t=10423 A0 process critical=power(47%) energy=98
t=10441 A1 gather critical=power(47%) energy=99
t=10454 A0 deposit critical=power(47%) energy=100
t=10460 A0 process critical=power(46%) energy=100
t=10469 A1 gather critical=power(46%) energy=99
t=10497 A0 deposit critical=power(46%) energy=100
t=10505 A0 process critical=power(46%) energy=100
t=10551 A0 deposit critical=power(45%) energy=100
t=10570 A0 process critical=power(45%) energy=100
t=10609 A0 deposit critical=power(44%) energy=100
t=10726 A1 noop critical=power(42%) energy=92
t=10741 A1 process critical=power(42%) energy=94
t=10774 A1 deposit critical=power(41%) energy=99
t=10785 A1 process critical=power(47%) energy=100
t=10817 A0 gather critical=power(47%) energy=100
t=10826 A1 deposit critical=power(46%) energy=100
t=10828 A1 process critical=power(48%) energy=100
t=10843 A0 gather critical=power(48%) energy=100
t=10877 A1 deposit critical=power(48%) energy=100
t=10886 A0 gather critical=power(49%) energy=99
t=10899 A1 process critical=power(49%) energy=100
t=10915 A0 gather critical=power(49%) energy=99
t=10945 A1 deposit critical=power(49%) energy=100
t=11167 A1 gather critical=power(47%) energy=100
t=11190 A0 noop critical=power(46%) energy=91
t=11213 A1 gather critical=power(46%) energy=100
t=11222 A0 process critical=power(46%) energy=96
t=11234 A1 gather critical=power(46%) energy=99
t=11257 A1 gather critical=power(45%) energy=99
t=11264 A0 deposit critical=power(45%) energy=100
t=11271 A0 process critical=power(47%) energy=100
t=11311 A0 deposit critical=power(46%) energy=100
t=11326 A0 process critical=power(48%) energy=100
t=11357 A0 deposit critical=power(48%) energy=100
t=11371 A0 process critical=power(50%) energy=100
t=11404 A0 deposit critical=power(49%) energy=100
t=11510 A1 noop critical=power(49%) energy=90
t=11516 A1 process critical=power(49%) energy=91
t=11548 A1 deposit critical=power(49%) energy=95
t=11564 A1 process critical=power(50%) energy=98
t=11602 A0 gather critical=power(50%) energy=100
t=11614 A1 deposit critical=power(50%) energy=100
t=11629 A1 process critical=thermal(50%) energy=100
t=11640 A0 gather critical=thermal(50%) energy=100
t=11662 A1 deposit critical=thermal(49%) energy=100
t=11674 A0 gather critical=thermal(49%) energy=99
t=11686 A1 process critical=thermal(49%) energy=100
t=11693 A0 gather critical=thermal(49%) energy=99
t=11733 A1 deposit critical=thermal(49%) energy=100
t=11921 A1 gather critical=thermal(47%) energy=100
t=11945 A0 noop critical=thermal(47%) energy=91
t=11952 A1 gather critical=thermal(46%) energy=99
t=11969 A0 process critical=thermal(46%) energy=95
t=11989 A1 gather critical=thermal(46%) energy=98
t=12000 A0 deposit critical=thermal(46%) energy=99
t=12017 A0 process critical=thermal(46%) energy=100
t=12037 A1 gather critical=thermal(46%) energy=97
t=12064 A0 deposit critical=thermal(45%) energy=100
t=12069 A0 process critical=thermal(45%) energy=100
t=12105 A0 deposit critical=thermal(45%) energy=100
t=12117 A0 process critical=thermal(45%) energy=100
t=12152 A0 deposit critical=thermal(44%) energy=100
t=12264 A1 noop critical=thermal(43%) energy=91
t=12276 A1 process critical=thermal(43%) energy=93
t=12310 A1 deposit critical=thermal(43%) energy=97
t=12324 A1 process critical=thermal(45%) energy=99
t=12329 A0 gather critical=thermal(45%) energy=100
t=12346 A0 gather critical=thermal(45%) energy=99
t=12367 A1 deposit critical=thermal(44%) energy=100
t=12373 A0 gather critical=thermal(46%) energy=98
t=12374 A1 process critical=thermal(46%) energy=100
t=12410 A1 deposit critical=thermal(46%) energy=100
t=12417 A1 process critical=biofilter(47%) energy=100
t=12448 A1 deposit critical=biofilter(47%) energy=100
t=12591 A0 noop critical=biofilter(46%) energy=92
t=12607 A0 process critical=biofilter(46%) energy=94
t=12638 A0 deposit critical=biofilter(46%) energy=98
t=12652 A0 process critical=biofilter(46%) energy=100
t=12693 A0 deposit critical=biofilter(46%) energy=100
t=12708 A0 process critical=biofilter(46%) energy=100
t=12739 A1 gather critical=power(45%) energy=100
t=12750 A0 deposit critical=power(45%) energy=100
t=12771 A1 gather critical=power(45%) energy=99
t=12789 A1 gather critical=power(44%) energy=99
t=12809 A1 gather critical=power(44%) energy=98
t=12983 A0 gather critical=power(41%) energy=100
t=13018 A0 gather critical=power(41%) energy=100
t=13184 A1 noop critical=power(38%) energy=90
t=13185 A1 process critical=power(38%) energy=90
t=13221 A1 deposit critical=power(37%) energy=95
t=13235 A1 process critical=power(37%) energy=97
t=13279 A0 noop critical=power(36%) energy=94
t=13291 A1 deposit critical=power(36%) energy=100
t=13306 A0 process critical=power(36%) energy=98
t=13333 A1 process critical=power(35%) energy=100
t=13345 A0 deposit critical=power(35%) energy=100
t=13351 A0 process critical=power(41%) energy=100
t=13375 A1 deposit critical=power(41%) energy=100
t=13391 A1 process critical=power(40%) energy=100
t=13396 A0 deposit critical=power(40%) energy=100
t=13425 A1 deposit critical=power(42%) energy=100
t=13609 A0 gather critical=power(39%) energy=100
t=13628 A0 gather critical=power(39%) energy=100
t=13646 A1 gather critical=power(38%) energy=100
t=13678 A1 gather critical=power(38%) energy=100
t=13702 A1 gather critical=power(37%) energy=99
t=13719 A1 gather critical=power(37%) energy=99
t=13890 A0 noop critical=power(34%) energy=91
t=13900 A0 process critical=power(34%) energy=93
t=13941 A0 deposit critical=power(33%) energy=98
t=13950 A0 process critical=power(37%) energy=99
t=13984 A1 noop critical=power(37%) energy=92
t=13991 A0 deposit critical=power(37%) energy=100
t=14011 A1 process critical=power(38%) energy=96
t=14051 A1 deposit critical=power(38%) energy=100
t=14059 A1 process critical=biofilter(39%) energy=100
t=14096 A1 deposit critical=power(39%) energy=100
t=14097 A1 process critical=biofilter(39%) energy=100
t=14133 A1 deposit critical=biofilter(39%) energy=100
t=14139 A1 process critical=biofilter(39%) energy=100
t=14184 A1 deposit critical=biofilter(39%) energy=100
t=14234 A0 gather critical=biofilter(39%) energy=100
t=14257 A0 gather critical=biofilter(38%) energy=100
t=14285 A0 gather critical=biofilter(38%) energy=99
t=14306 A0 gather critical=biofilter(38%) energy=99
t=14481 A1 gather critical=biofilter(37%) energy=100
t=14507 A1 gather critical=biofilter(37%) energy=99
t=14537 A1 gather critical=biofilter(37%) energy=99
t=14555 A0 noop critical=biofilter(37%) energy=91
t=14562 A1 gather critical=biofilter(37%) energy=98
t=14573 A0 process critical=biofilter(37%) energy=93
t=14608 A0 deposit critical=power(36%) energy=98
t=14620 A0 process critical=biofilter(37%) energy=100
t=14671 A0 deposit critical=biofilter(37%) energy=100
t=14672 A0 process critical=biofilter(37%) energy=100
t=14705 A0 deposit critical=biofilter(36%) energy=100
t=14721 A0 process critical=biofilter(36%) energy=100
t=14769 A0 deposit critical=biofilter(36%) energy=100
t=14955 A1 noop critical=biofilter(35%) energy=92
t=14972 A1 process critical=biofilter(35%) energy=94
t=15005 A1 deposit critical=biofilter(35%) energy=99
t=15023 A1 process critical=power(38%) energy=100
t=15063 A0 gather critical=power(37%) energy=100
t=15079 A1 deposit critical=power(37%) energy=100
t=15090 A0 gather critical=power(37%) energy=99
t=15102 A1 process critical=power(36%) energy=100
t=15118 A0 gather critical=power(36%) energy=99
t=15151 A1 deposit critical=power(36%) energy=100
t=15156 A0 gather critical=power(35%) energy=98
t=15175 A1 process critical=power(35%) energy=100
t=15223 A1 deposit critical=power(34%) energy=100
t=15429 A1 gather critical=power(31%) energy=100
t=15458 A1 gather critical=power(30%) energy=100
t=15482 A1 gather critical=power(30%) energy=99
t=15544 A0 noop critical=power(29%) energy=91
t=15560 A0 process critical=power(29%) energy=94
t=15606 A0 deposit critical=power(28%) energy=100
t=15612 A0 process critical=power(28%) energy=100
t=15646 A0 deposit critical=power(27%) energy=100
t=15663 A0 process critical=power(27%) energy=100
t=15702 A0 deposit critical=power(26%) energy=100
t=15703 A0 process critical=power(26%) energy=100
t=15732 A1 noop critical=power(26%) energy=92
t=15752 A1 process critical=power(26%) energy=95
t=15768 A0 deposit critical=power(25%) energy=100
t=15799 A1 deposit critical=power(25%) energy=100
t=15805 A1 process critical=power(31%) energy=100
t=15839 A1 deposit critical=power(30%) energy=100
t=15849 A1 process critical=power(32%) energy=100
t=15882 A1 deposit critical=power(32%) energy=100
t=15977 A0 gather critical=power(32%) energy=100
t=16095 A1 gather critical=power(30%) energy=100
t=16120 A1 gather critical=power(30%) energy=100
t=16144 A1 gather critical=power(29%) energy=99
t=16165 A1 gather critical=power(29%) energy=99
t=16228 A0 noop critical=power(28%) energy=93
t=16234 A0 process critical=power(28%) energy=93
t=16278 A0 deposit critical=power(27%) energy=99
t=16433 A1 noop critical=power(27%) energy=92
t=16442 A1 process critical=power(26%) energy=93
t=16482 A0 gather critical=power(26%) energy=100
t=16495 A1 deposit critical=power(25%) energy=100
t=16504 A1 process critical=power(27%) energy=100
t=16509 A0 gather critical=power(27%) energy=100
t=16527 A0 gather critical=power(27%) energy=99
t=16542 A1 deposit critical=power(27%) energy=100
t=16554 A1 process critical=power(29%) energy=100
t=16585 A1 deposit critical=power(28%) energy=100
t=16600 A1 process critical=power(30%) energy=100
t=16635 A1 deposit critical=power(29%) energy=100
t=16774 A0 noop critical=power(29%) energy=91
t=16791 A0 process critical=power(29%) energy=94
t=16824 A0 deposit critical=power(28%) energy=98
t=16841 A0 process critical=power(30%) energy=100
t=16859 A1 gather critical=power(30%) energy=100
t=16873 A0 deposit critical=power(29%) energy=100
t=16896 A0 process critical=power(31%) energy=100
t=16916 A1 gather critical=power(31%) energy=100
t=16927 A0 deposit critical=power(30%) energy=100
t=16943 A1 gather critical=power(32%) energy=99
t=16964 A1 gather critical=power(32%) energy=99
t=17139 A0 gather critical=power(29%) energy=100
t=17156 A0 gather critical=power(29%) energy=100
t=17178 A0 gather critical=power(28%) energy=99
t=17206 A0 gather critical=power(28%) energy=99
t=17220 A1 noop critical=power(28%) energy=91
t=17233 A1 process critical=power(27%) energy=93
t=17265 A1 deposit critical=power(27%) energy=98
t=17275 A1 process critical=power(29%) energy=99
t=17313 A1 deposit critical=power(28%) energy=100
t=17329 A1 process critical=power(30%) energy=100
t=17366 A1 deposit critical=power(29%) energy=100
t=17383 A1 process critical=power(31%) energy=100
t=17420 A1 deposit critical=power(30%) energy=100
t=17479 A0 noop critical=power(31%) energy=91
t=17485 A0 process critical=power(31%) energy=92
t=17516 A0 deposit critical=power(31%) energy=96
t=17533 A0 process critical=power(32%) energy=98
t=17566 A0 deposit critical=power(32%) energy=100
t=17570 A0 process critical=power(34%) energy=100
t=17608 A0 deposit critical=power(33%) energy=100
t=17626 A0 process critical=power(35%) energy=100
t=17648 A1 gather critical=power(35%) energy=100
t=17663 A0 deposit critical=power(34%) energy=100
t=17677 A1 gather critical=power(36%) energy=100
t=17700 A1 gather critical=power(36%) energy=99
t=17725 A1 gather critical=power(35%) energy=99
t=17873 A0 gather critical=power(33%) energy=100
t=17968 A1 noop critical=power(31%) energy=90
t=17982 A1 process critical=power(31%) energy=92
