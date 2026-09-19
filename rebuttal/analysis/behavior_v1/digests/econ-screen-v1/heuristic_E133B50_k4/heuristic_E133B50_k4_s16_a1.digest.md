## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k4/s16_a1 controller=heuristic condition=heuristic_E133B50_k4 config=econ_m133_b50_1x arm=k4 K=4 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=25.48 cv=1.80 dispatches=707 log_steps=596 deposits(bin)=178
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=9641 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=47 P=18 B=15 (OBS t=2007) I=100.0
t=3600 20% T=40 P=29 B=28 (OBS t=3500) I=100.0
t=5400 30% T=34 P=39 B=39 (OBS t=5500) I=100.0
t=7200 40% T=35 P=33 B=36 (OBS t=7003) I=100.0
t=9000 50% T=44 P=28 B=31 (OBS t=9000) I=100.0
t=10800 60% T=46 P=25 B=27 (OBS t=11001) I=100.0
t=12600 70% T=44 P=28 B=27 (OBS t=12501) I=100.0
t=14400 80% T=44 P=25 B=25 (OBS t=14504) I=100.0
t=16200 90% T=43 P=21 B=21 (OBS t=16001) I=100.0
t=18000 100% T=39 P=18 B=17 (OBS t=18000) I=100.0
t=1623 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-607 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=607-1451 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1451-2103 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2103-2940 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=2940-3594 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3594-4452 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4452-4913 A0.C7 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=4913-5497 A0.C8 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=5497-6023 A0.C9 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=6023-6675 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=6675-7328 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7328-7903 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=7903-8756 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=8756-9223 A0.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9223-9867 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=9867-10706 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=10706-11299 A0.C17 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=11299-11885 A0.C18 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=11885-12496 A0.C19 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=12496-13341 A0.C20 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=13341-13996 A0.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=13996-14466 A0.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14466-15003 A0.C23 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=15003-15591 A0.C24 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=15591-16065 A0.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16065-16926 A0.C26 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=16926-17390 A0.C27 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=17390-18000 A0.C28 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x3
t=0-18000 A0 SUMMARY cycles=28 gathers/trip={1: 4, 2: 2, 3: 6, 4: 16} zone_lanes={'T': 13, 'B/T': 28, 'P': 49} mean_cycle=642t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 90, 'noop': 28, 'process': 90, 'deposit': 89}
t=24-625 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=625-1481 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1481-2129 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2129-2971 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=2971-3601 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3601-4457 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4457-4858 A1.C7 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=4858-5439 A1.C8 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=5439-5898 A1.C9 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=5898-6485 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=6485-7087 A1.C11 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=7087-7721 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=7721-8241 A1.C13 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3
t=8241-8711 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8711-9180 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9180-9761 A1.C16 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=9761-10401 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=10401-11250 A1.C18 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=11250-11783 A1.C19 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=11783-12457 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=12457-13317 A1.C21 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=13317-13851 A1.C22 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=13851-14494 A1.C23 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=14494-15366 A1.C24 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=15366-15967 A1.C25 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3
t=15967-16442 A1.C26 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16442-17075 A1.C27 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=17075-17722 A1.C28 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=17722-18000 A1.C29 Z0>Z1 229t | gather x2 Z1(B/T)x2
t=0-18000 A1 SUMMARY cycles=29 gathers/trip={1: 4, 2: 4, 3: 5, 4: 16} zone_lanes={'T': 14, 'B/T': 26, 'P': 51} mean_cycle=620t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 91, 'noop': 28, 'process': 89, 'deposit': 89}

## E. EVENT LOG
t=0 E.1 warn: 6 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17861-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17861 A0 noop critical=power(33%) energy=91
t=17865 A0 process critical=power(33%) energy=91
t=17897 A0 deposit critical=power(32%) energy=95
t=17902 A0 process critical=biofilter(34%) energy=96
t=17935 A0 deposit critical=biofilter(33%) energy=100
t=17937 A0 process critical=biofilter(33%) energy=100
t=17970 A0 deposit critical=biofilter(33%) energy=100
t=17971 A0 process critical=biofilter(33%) energy=100
t=17973 A1 gather critical=biofilter(33%) energy=100
t=17990 A1 gather critical=biofilter(33%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=62 {'move_to': 2, 'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=52 | per-agent A0:31 A1:31
t=1800-3600 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=3600-5400 log_steps=53 {'gather': 17, 'noop': 6, 'process': 16, 'deposit': 14} bin_action_starts=43 | per-agent A0:27 A1:26
t=5400-7200 log_steps=65 {'deposit': 20, 'process': 19, 'gather': 20, 'noop': 6} bin_action_starts=52 | per-agent A0:34 A1:31
t=7200-9000 log_steps=60 {'deposit': 19, 'process': 18, 'gather': 18, 'noop': 5} bin_action_starts=49 | per-agent A0:32 A1:28
t=9000-10800 log_steps=59 {'noop': 6, 'process': 17, 'deposit': 17, 'gather': 19} bin_action_starts=47 | per-agent A0:29 A1:30
t=10800-12600 log_steps=59 {'gather': 15, 'noop': 6, 'process': 19, 'deposit': 19} bin_action_starts=45 | per-agent A0:30 A1:29
t=12600-14400 log_steps=56 {'gather': 19, 'noop': 5, 'process': 16, 'deposit': 16} bin_action_starts=45 | per-agent A0:27 A1:29
t=14400-16200 log_steps=52 {'process': 16, 'noop': 6, 'deposit': 16, 'gather': 14} bin_action_starts=43 | per-agent A0:24 A1:28
t=16200-18000 log_steps=60 {'gather': 19, 'noop': 6, 'process': 18, 'deposit': 17} bin_action_starts=47 | per-agent A0:29 A1:31
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 2000:2 3000:1 4000:2 5000:2 7000:4 8000:1 9000:3 10000:5 12000:2 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 47/181

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=4 A1 move_to critical=thermal(40%) energy=100
t=164 A0 gather critical=thermal(38%) energy=100
t=169 A1 gather critical=thermal(38%) energy=100
t=185 A0 gather critical=thermal(38%) energy=99
t=190 A1 gather critical=thermal(38%) energy=99
t=203 A0 gather critical=thermal(38%) energy=98
t=211 A1 gather critical=thermal(38%) energy=98
t=219 A0 gather critical=thermal(38%) energy=97
t=230 A1 gather critical=thermal(38%) energy=97
t=435 A0 noop critical=thermal(36%) energy=91
t=441 A1 noop critical=thermal(36%) energy=90
t=444 A0 process critical=thermal(36%) energy=92
t=448 A1 process critical=thermal(36%) energy=91
t=475 A0 deposit critical=thermal(35%) energy=96
t=481 A0 process critical=biofilter(38%) energy=97
t=486 A1 deposit critical=biofilter(38%) energy=96
t=491 A1 process critical=biofilter(38%) energy=97
t=512 A0 deposit critical=biofilter(38%) energy=100
t=514 A0 process critical=biofilter(38%) energy=100
t=524 A1 deposit critical=biofilter(38%) energy=100
t=529 A1 process critical=biofilter(38%) energy=100
t=546 A0 deposit critical=biofilter(37%) energy=100
t=547 A0 process critical=biofilter(37%) energy=100
t=563 A1 deposit critical=biofilter(37%) energy=100
t=570 A1 process critical=biofilter(37%) energy=100
t=581 A0 deposit critical=biofilter(37%) energy=100
t=601 A1 deposit critical=biofilter(37%) energy=100
t=859 A0 gather critical=power(36%) energy=100
t=877 A1 gather critical=power(36%) energy=100
t=878 A0 gather critical=power(36%) energy=99
t=893 A1 gather critical=power(35%) energy=99
t=894 A0 gather critical=power(35%) energy=99
t=910 A1 gather critical=power(35%) energy=99
t=912 A0 gather critical=power(35%) energy=98
t=926 A1 gather critical=power(35%) energy=98
t=1282 A0 noop critical=power(29%) energy=90
t=1289 A0 process critical=power(29%) energy=91
t=1299 A1 noop critical=power(29%) energy=90
t=1304 A1 process critical=power(29%) energy=91
t=1323 A0 deposit critical=power(28%) energy=96
t=1329 A0 process critical=power(28%) energy=97
t=1335 A1 deposit critical=power(28%) energy=95
t=1340 A1 process critical=power(28%) energy=96
t=1360 A0 deposit critical=power(28%) energy=100
t=1361 A0 process critical=power(28%) energy=100
t=1373 A1 deposit critical=power(27%) energy=100
t=1377 A1 process critical=power(27%) energy=100
t=1392 A0 deposit critical=power(27%) energy=100
t=1395 A0 process critical=power(27%) energy=100
t=1408 A1 deposit critical=power(27%) energy=100
t=1416 A1 process critical=power(27%) energy=100
t=1427 A0 deposit critical=power(27%) energy=100
t=1450 A1 deposit critical=power(26%) energy=100
t=1623 A0 gather critical=power(23%) energy=100
t=1639 A0 gather critical=power(23%) energy=100
t=1656 A1 gather critical=power(23%) energy=100
t=1658 A0 gather critical=power(23%) energy=99
t=1676 A1 gather critical=power(23%) energy=100
t=1679 A0 gather critical=power(22%) energy=99
t=1695 A1 gather critical=power(22%) energy=99
t=1712 A1 gather critical=power(22%) energy=99
t=1925 A0 noop critical=power(18%) energy=90
t=1929 A0 process critical=power(18%) energy=91
t=1955 A1 noop critical=power(18%) energy=90
t=1957 A1 process critical=power(18%) energy=91
t=1960 A0 deposit critical=power(18%) energy=95
t=1964 A0 process critical=power(24%) energy=95
t=1990 A1 deposit critical=power(23%) energy=95
t=1994 A1 process critical=power(29%) energy=96
t=1998 A0 deposit critical=power(29%) energy=100
t=2007 A0 process critical=biofilter(31%) energy=100
t=2030 A1 deposit critical=biofilter(31%) energy=100
t=2036 A1 process critical=biofilter(31%) energy=100
t=2041 A0 deposit critical=biofilter(31%) energy=100
t=2044 A0 process critical=biofilter(31%) energy=100
t=2069 A1 deposit critical=biofilter(30%) energy=100
t=2074 A1 process critical=biofilter(30%) energy=100
t=2077 A0 deposit critical=biofilter(30%) energy=100
t=2105 A1 deposit critical=biofilter(30%) energy=100
t=2353 A0 gather critical=biofilter(29%) energy=100
t=2370 A0 gather critical=biofilter(29%) energy=99
t=2379 A1 gather critical=biofilter(29%) energy=100
t=2387 A0 gather critical=biofilter(29%) energy=99
t=2399 A1 gather critical=biofilter(29%) energy=99
t=2404 A0 gather critical=biofilter(29%) energy=98
t=2415 A1 gather critical=biofilter(29%) energy=99
t=2431 A1 gather critical=biofilter(29%) energy=98
t=2770 A0 noop critical=biofilter(27%) energy=91
t=2774 A0 process critical=biofilter(27%) energy=91
t=2799 A1 noop critical=biofilter(27%) energy=91
t=2803 A1 process critical=biofilter(27%) energy=91
t=2807 A0 deposit critical=biofilter(27%) energy=95
t=2810 A0 process critical=biofilter(31%) energy=96
t=2834 A1 deposit critical=biofilter(31%) energy=95
t=2835 A1 process critical=biofilter(35%) energy=95
t=2843 A0 deposit critical=biofilter(35%) energy=100
t=2845 A0 process critical=biofilter(39%) energy=100
t=2869 A1 deposit critical=biofilter(39%) energy=100
t=2872 A1 process critical=biofilter(43%) energy=100
t=2879 A0 deposit critical=biofilter(43%) energy=100
t=2881 A0 process critical=biofilter(47%) energy=100
t=2904 A1 deposit critical=biofilter(47%) energy=100
t=2906 A1 process critical=power(50%) energy=100
t=2915 A0 deposit critical=power(50%) energy=100
t=2942 A1 deposit critical=power(50%) energy=100
t=3115 A0 gather critical=power(47%) energy=100
t=3134 A0 gather critical=power(47%) energy=100
t=3144 A1 gather critical=power(46%) energy=100
t=3156 A0 gather critical=power(46%) energy=99
t=3163 A1 gather critical=power(46%) energy=100
t=3175 A0 gather critical=power(46%) energy=99
t=3179 A1 gather critical=power(46%) energy=99
t=3195 A1 gather critical=power(46%) energy=99
t=3417 A0 noop critical=power(42%) energy=90
t=3423 A0 process critical=power(42%) energy=91
t=3437 A1 noop critical=power(42%) energy=90
t=3441 A1 process critical=power(42%) energy=91
t=3454 A0 deposit critical=power(41%) energy=95
t=3460 A0 process critical=power(47%) energy=96
t=3472 A1 deposit critical=power(47%) energy=95
t=3474 A1 process critical=power(53%) energy=95
t=3494 A0 deposit critical=power(53%) energy=100
t=3497 A0 process critical=biofilter(56%) energy=100
t=3508 A1 deposit critical=biofilter(56%) energy=100
t=3509 A1 process critical=biofilter(56%) energy=100
t=3530 A0 deposit critical=biofilter(56%) energy=100
t=3535 A0 process critical=biofilter(56%) energy=100
t=3540 A1 deposit critical=biofilter(56%) energy=100
t=3542 A1 process critical=biofilter(56%) energy=100
t=3570 A0 deposit critical=biofilter(56%) energy=100
t=3579 A1 deposit critical=biofilter(56%) energy=100
t=3848 A0 gather critical=biofilter(54%) energy=100
t=3853 A1 gather critical=biofilter(54%) energy=100
t=3864 A0 gather critical=biofilter(54%) energy=99
t=3869 A1 gather critical=biofilter(54%) energy=99
t=3882 A0 gather critical=biofilter(54%) energy=99
t=3886 A1 gather critical=biofilter(54%) energy=99
t=3899 A0 gather critical=biofilter(54%) energy=98
t=3908 A1 gather critical=biofilter(54%) energy=98
t=4268 A0 noop critical=biofilter(52%) energy=91
t=4274 A1 noop critical=biofilter(52%) energy=90
t=4277 A0 process critical=biofilter(52%) energy=92
t=4281 A1 process critical=biofilter(52%) energy=91
t=4308 A0 deposit critical=biofilter(52%) energy=96
t=4309 A0 process critical=biofilter(56%) energy=96
t=4314 A1 deposit critical=biofilter(56%) energy=96
t=4318 A1 process critical=biofilter(60%) energy=96
t=4342 A0 deposit critical=biofilter(60%) energy=100
t=4348 A0 process critical=biofilter(64%) energy=100
t=4353 A1 deposit critical=biofilter(64%) energy=100
t=4354 A1 process critical=biofilter(68%) energy=100
t=4385 A0 deposit critical=biofilter(68%) energy=100
t=4389 A1 deposit critical=thermal(71%) energy=100
t=4396 A0 process critical=thermal(71%) energy=100
t=4399 A1 process critical=thermal(71%) energy=100
t=4429 A0 deposit critical=thermal(70%) energy=100
t=4430 A1 deposit critical=thermal(70%) energy=100
t=4593 A0 gather critical=thermal(69%) energy=100
t=4600 A1 gather critical=thermal(68%) energy=100
t=4610 A0 gather critical=thermal(68%) energy=99
t=4796 A1 noop critical=thermal(67%) energy=91
t=4800 A1 process critical=thermal(66%) energy=91
t=4813 A0 noop critical=thermal(66%) energy=91
t=4817 A0 process critical=thermal(66%) energy=91
t=4834 A1 deposit critical=thermal(66%) energy=96
t=4850 A0 deposit critical=power(66%) energy=96
t=4857 A0 process critical=power(66%) energy=97
t=4888 A0 deposit critical=power(66%) energy=100
t=5029 A1 gather critical=power(64%) energy=100
t=5048 A1 gather critical=power(63%) energy=100
t=5064 A1 gather critical=power(63%) energy=99
t=5088 A0 gather critical=power(63%) energy=100
t=5106 A0 gather critical=power(62%) energy=100
t=5124 A0 gather critical=power(62%) energy=99
t=5303 A1 noop critical=power(59%) energy=90
t=5306 A1 process critical=power(59%) energy=91
t=5338 A1 deposit critical=power(58%) energy=95
t=5345 A1 process critical=power(64%) energy=96
t=5362 A0 noop critical=power(64%) energy=90
t=5365 A0 process critical=power(64%) energy=90
t=5378 A1 deposit critical=power(64%) energy=100
t=5383 A1 process critical=thermal(69%) energy=100
t=5396 A0 deposit critical=thermal(69%) energy=94
t=5398 A0 process critical=thermal(69%) energy=95
t=5414 A1 deposit critical=thermal(68%) energy=100
t=5431 A0 deposit critical=thermal(68%) energy=99
t=5437 A0 process critical=thermal(68%) energy=100
t=5472 A0 deposit critical=thermal(68%) energy=100
t=5584 A1 gather critical=thermal(67%) energy=100
t=5601 A1 gather critical=thermal(66%) energy=99
t=5638 A0 gather critical=thermal(66%) energy=100
t=5659 A0 gather critical=thermal(66%) energy=99
t=5680 A0 gather critical=thermal(66%) energy=98
t=5802 A1 noop critical=thermal(64%) energy=90
t=5806 A1 process critical=thermal(64%) energy=91
t=5837 A1 deposit critical=thermal(64%) energy=95
t=5844 A1 process critical=thermal(66%) energy=96
t=5876 A1 deposit critical=thermal(66%) energy=100
t=5885 A0 noop critical=thermal(68%) energy=90
t=5893 A0 process critical=thermal(68%) energy=91
t=5924 A0 deposit critical=thermal(67%) energy=95
t=5930 A0 process critical=thermal(69%) energy=96
t=5967 A0 deposit critical=thermal(69%) energy=100
t=5968 A0 process critical=power(70%) energy=100
t=5999 A0 deposit critical=power(70%) energy=100
t=6042 A1 gather critical=power(69%) energy=100
t=6062 A1 gather critical=power(69%) energy=99
t=6079 A1 gather critical=power(68%) energy=98
t=6100 A1 gather critical=power(68%) energy=97
t=6196 A0 gather critical=power(66%) energy=100
t=6216 A0 gather critical=power(66%) energy=100
t=6236 A0 gather critical=power(66%) energy=99
t=6253 A0 gather critical=power(65%) energy=99
t=6312 A1 noop critical=power(64%) energy=90
t=6314 A1 process critical=power(64%) energy=91
t=6349 A1 deposit critical=power(64%) energy=95
t=6350 A1 process critical=power(64%) energy=95
t=6382 A1 deposit critical=power(63%) energy=100
t=6387 A1 process critical=power(63%) energy=100
t=6421 A1 deposit critical=power(63%) energy=100
t=6429 A1 process critical=power(63%) energy=100
t=6464 A1 deposit critical=power(62%) energy=100
t=6499 A0 noop critical=power(61%) energy=91
t=6502 A0 process critical=power(61%) energy=91
t=6534 A0 deposit critical=power(61%) energy=95
t=6538 A0 process critical=power(65%) energy=96
t=6576 A0 deposit critical=power(64%) energy=100
t=6582 A0 process critical=power(66%) energy=100
t=6613 A0 deposit critical=power(66%) energy=100
t=6619 A0 process critical=power(67%) energy=100
t=6651 A0 deposit critical=power(67%) energy=100
t=6660 A1 gather critical=power(69%) energy=100
t=6677 A1 gather critical=power(68%) energy=100
t=6700 A1 gather critical=power(68%) energy=99
t=6846 A0 gather critical=power(66%) energy=100
t=6863 A0 gather critical=power(65%) energy=100
t=6885 A0 gather critical=power(65%) energy=99
t=6908 A0 gather critical=power(65%) energy=99
t=6942 A1 noop critical=power(64%) energy=91
t=6949 A1 process critical=power(64%) energy=92
t=6983 A1 deposit critical=power(63%) energy=96
t=6989 A1 process critical=power(65%) energy=97
t=7023 A1 deposit critical=power(65%) energy=100
t=7027 A1 process critical=power(67%) energy=100
t=7061 A1 deposit critical=power(66%) energy=100
t=7153 A0 noop critical=power(67%) energy=90
t=7154 A0 process critical=power(67%) energy=90
t=7189 A0 deposit critical=power(66%) energy=95
t=7194 A0 process critical=power(68%) energy=96
t=7228 A0 deposit critical=power(67%) energy=100
t=7235 A0 process critical=thermal(68%) energy=100
t=7260 A1 gather critical=thermal(68%) energy=100
t=7268 A0 deposit critical=thermal(68%) energy=100
t=7271 A0 process critical=thermal(68%) energy=100
t=7277 A1 gather critical=thermal(68%) energy=100
t=7294 A1 gather critical=thermal(68%) energy=99
t=7307 A0 deposit critical=thermal(67%) energy=100
t=7314 A1 gather critical=thermal(67%) energy=99
t=7470 A0 gather critical=thermal(66%) energy=100
t=7487 A0 gather critical=thermal(66%) energy=99
t=7505 A0 gather critical=thermal(65%) energy=98
t=7523 A0 gather critical=thermal(65%) energy=97
t=7557 A1 noop critical=thermal(65%) energy=90
t=7563 A1 process critical=thermal(65%) energy=91
t=7595 A1 deposit critical=thermal(65%) energy=95
t=7598 A1 process critical=thermal(65%) energy=96
t=7630 A1 deposit critical=thermal(64%) energy=100
t=7631 A1 process critical=thermal(64%) energy=100
t=7663 A1 deposit critical=thermal(64%) energy=100
t=7668 A1 process critical=thermal(64%) energy=100
t=7700 A1 deposit critical=thermal(63%) energy=100
t=7737 A0 noop critical=thermal(63%) energy=90
t=7740 A0 process critical=thermal(63%) energy=91
t=7774 A0 deposit critical=thermal(63%) energy=95
t=7777 A0 process critical=thermal(65%) energy=95
t=7808 A0 deposit critical=thermal(64%) energy=100
t=7812 A0 process critical=thermal(66%) energy=100
t=7846 A0 deposit critical=thermal(66%) energy=100
t=7851 A0 process critical=biofilter(68%) energy=100
t=7862 A1 gather critical=biofilter(68%) energy=100
t=7879 A1 gather critical=thermal(68%) energy=99
t=7882 A0 deposit critical=thermal(68%) energy=100
t=7897 A1 gather critical=biofilter(68%) energy=98
t=8106 A1 noop critical=biofilter(67%) energy=91
t=8112 A1 process critical=biofilter(67%) energy=92
t=8145 A1 deposit critical=power(66%) energy=96
t=8149 A1 process critical=power(66%) energy=97
t=8153 A0 gather critical=power(66%) energy=100
t=8170 A0 gather critical=power(66%) energy=99
t=8181 A1 deposit critical=power(66%) energy=100
t=8185 A1 process critical=power(66%) energy=100
t=8187 A0 gather critical=power(66%) energy=99
t=8203 A0 gather critical=power(65%) energy=98
t=8216 A1 deposit critical=power(65%) energy=100
t=8412 A1 gather critical=power(62%) energy=100
t=8582 A0 noop critical=power(59%) energy=90
t=8587 A0 process critical=power(59%) energy=91
t=8618 A0 deposit critical=power(59%) energy=95
t=8625 A0 process critical=power(59%) energy=96
t=8651 A1 noop critical=power(58%) energy=91
t=8652 A1 process critical=power(58%) energy=91
t=8657 A0 deposit critical=power(58%) energy=100
t=8658 A0 process critical=power(58%) energy=100
t=8687 A1 deposit critical=power(58%) energy=96
t=8698 A0 deposit critical=power(61%) energy=100
t=8699 A0 process critical=power(61%) energy=100
t=8731 A0 deposit critical=power(61%) energy=100
t=8882 A1 gather critical=power(58%) energy=100
t=8934 A0 gather critical=power(57%) energy=100
t=9116 A1 noop critical=power(54%) energy=90
t=9122 A1 process critical=power(54%) energy=91
t=9156 A1 deposit critical=power(54%) energy=95
t=9168 A0 noop critical=power(56%) energy=90
t=9169 A0 process critical=power(56%) energy=90
t=9201 A0 deposit critical=power(55%) energy=94
t=9352 A1 gather critical=power(55%) energy=100
t=9371 A1 gather critical=power(54%) energy=100
t=9388 A1 gather critical=power(54%) energy=99
t=9395 A0 gather critical=power(54%) energy=100
t=9414 A0 gather critical=power(54%) energy=100
t=9432 A0 gather critical=power(53%) energy=99
t=9449 A0 gather critical=power(53%) energy=99
t=9628 A1 noop critical=power(50%) energy=90
t=9633 A1 process critical=power(50%) energy=91
t=9667 A1 deposit critical=power(49%) energy=96
t=9670 A1 process critical=power(51%) energy=96
t=9690 A0 noop critical=power(51%) energy=90
t=9693 A0 process critical=power(51%) energy=91
t=9702 A1 deposit critical=power(51%) energy=100
t=9709 A1 process critical=power(53%) energy=100
t=9728 A0 deposit critical=power(52%) energy=95
t=9734 A0 process critical=power(54%) energy=96
t=9740 A1 deposit critical=power(54%) energy=100
t=9765 A0 deposit critical=power(56%) energy=100
t=9767 A0 process critical=power(58%) energy=100
t=9803 A0 deposit critical=power(57%) energy=100
t=9811 A0 process critical=biofilter(59%) energy=100
t=9842 A0 deposit critical=power(59%) energy=100
t=9936 A1 gather critical=biofilter(58%) energy=100
t=9954 A1 gather critical=biofilter(58%) energy=100
t=9971 A1 gather critical=biofilter(58%) energy=99
t=9988 A1 gather critical=biofilter(58%) energy=99
t=10120 A0 gather critical=power(56%) energy=100
t=10136 A0 gather critical=power(56%) energy=99
t=10152 A0 gather critical=power(55%) energy=99
t=10168 A0 gather critical=power(55%) energy=98
t=10231 A1 noop critical=power(54%) energy=90
t=10236 A1 process critical=power(54%) energy=91
t=10270 A1 deposit critical=power(54%) energy=95
t=10273 A1 process critical=power(56%) energy=96
t=10306 A1 deposit critical=power(55%) energy=100
t=10307 A1 process critical=biofilter(57%) energy=100
t=10340 A1 deposit critical=power(56%) energy=100
t=10347 A1 process critical=biofilter(56%) energy=100
t=10380 A1 deposit critical=biofilter(56%) energy=100
t=10540 A0 noop critical=biofilter(56%) energy=90
t=10541 A0 process critical=biofilter(56%) energy=91
t=10575 A0 deposit critical=biofilter(55%) energy=95
t=10577 A0 process critical=biofilter(55%) energy=95
t=10608 A0 deposit critical=biofilter(55%) energy=99
t=10612 A0 process critical=biofilter(55%) energy=100
t=10644 A0 deposit critical=biofilter(55%) energy=100
t=10648 A0 process critical=biofilter(55%) energy=100
t=10653 A1 gather critical=biofilter(55%) energy=100
t=10669 A1 gather critical=biofilter(55%) energy=99
t=10682 A0 deposit critical=power(55%) energy=100
t=10691 A1 gather critical=power(55%) energy=99
t=10709 A1 gather critical=power(54%) energy=98
t=10879 A0 gather critical=power(52%) energy=100
t=10897 A0 gather critical=power(51%) energy=100
t=10915 A0 gather critical=power(51%) energy=99
t=11079 A1 noop critical=power(48%) energy=91
t=11084 A1 process critical=power(48%) energy=91
t=11115 A1 deposit critical=power(48%) energy=95
t=11120 A1 process critical=power(48%) energy=96
t=11151 A1 deposit critical=power(47%) energy=100
t=11153 A0 noop critical=power(47%) energy=90
t=11158 A1 process critical=power(47%) energy=100
t=11160 A0 process critical=power(47%) energy=91
t=11192 A1 deposit critical=power(46%) energy=100
t=11194 A0 deposit critical=power(46%) energy=96
t=11198 A1 process critical=power(50%) energy=100
t=11204 A0 process critical=power(50%) energy=97
t=11229 A1 deposit critical=power(50%) energy=100
t=11241 A0 deposit critical=power(50%) energy=100
t=11242 A0 process critical=power(52%) energy=100
t=11277 A0 deposit critical=power(51%) energy=100
t=11424 A1 gather critical=power(51%) energy=100
t=11442 A1 gather critical=power(50%) energy=100
t=11470 A0 gather critical=power(50%) energy=100
t=11489 A0 gather critical=power(50%) energy=100
t=11507 A0 gather critical=power(49%) energy=99
t=11682 A1 noop critical=power(46%) energy=91
t=11689 A1 process critical=power(46%) energy=92
t=11720 A1 deposit critical=power(46%) energy=96
t=11727 A1 process critical=power(48%) energy=97
t=11749 A0 noop critical=power(47%) energy=91
t=11758 A0 process critical=power(47%) energy=92
t=11760 A1 deposit critical=power(47%) energy=100
t=11789 A0 deposit critical=power(49%) energy=96
t=11792 A0 process critical=power(51%) energy=96
t=11825 A0 deposit critical=power(50%) energy=100
t=11827 A0 process critical=power(52%) energy=100
t=11860 A0 deposit critical=power(51%) energy=100
t=11957 A1 gather critical=power(52%) energy=100
t=11974 A1 gather critical=power(52%) energy=100
t=11993 A1 gather critical=power(51%) energy=99
t=12011 A1 gather critical=power(51%) energy=99
t=12056 A0 gather critical=power(50%) energy=100
t=12075 A0 gather critical=power(50%) energy=100
t=12093 A0 gather critical=power(50%) energy=99
t=12255 A1 noop critical=power(47%) energy=91
t=12258 A1 process critical=power(47%) energy=91
t=12293 A1 deposit critical=power(46%) energy=96
t=12299 A1 process critical=power(48%) energy=96
t=12333 A0 noop critical=power(48%) energy=90
t=12335 A1 deposit critical=power(48%) energy=100
t=12339 A0 process critical=power(50%) energy=91
t=12341 A1 process critical=power(50%) energy=100
t=12372 A0 deposit critical=power(49%) energy=96
t=12380 A1 deposit critical=power(51%) energy=100
t=12389 A0 process critical=power(53%) energy=98
t=12390 A1 process critical=power(53%) energy=100
t=12420 A0 deposit critical=power(52%) energy=100
t=12425 A1 deposit critical=power(54%) energy=100
t=12432 A0 process critical=biofilter(55%) energy=100
t=12471 A0 deposit critical=biofilter(55%) energy=100
t=12710 A1 gather critical=biofilter(54%) energy=100
t=12728 A1 gather critical=power(53%) energy=99
t=12748 A1 gather critical=power(53%) energy=99
t=12754 A0 gather critical=power(53%) energy=100
t=12765 A1 gather critical=power(53%) energy=98
t=12770 A0 gather critical=power(53%) energy=99
t=12786 A0 gather critical=power(52%) energy=99
t=12804 A0 gather critical=power(52%) energy=98
t=13137 A1 noop critical=power(47%) energy=91
t=13145 A1 process critical=power(46%) energy=92
t=13174 A0 noop critical=power(46%) energy=90
t=13176 A0 process critical=power(46%) energy=90
t=13181 A1 deposit critical=power(46%) energy=97
t=13186 A1 process critical=power(46%) energy=97
t=13208 A0 deposit critical=power(45%) energy=95
t=13214 A0 process critical=power(45%) energy=95
t=13220 A1 deposit critical=power(45%) energy=100
t=13224 A1 process critical=power(45%) energy=100
t=13245 A0 deposit critical=power(45%) energy=100
t=13247 A0 process critical=power(45%) energy=100
t=13257 A1 deposit critical=power(45%) energy=100
t=13262 A1 process critical=power(44%) energy=100
t=13278 A0 deposit critical=power(44%) energy=100
t=13281 A0 process critical=power(44%) energy=100
t=13293 A1 deposit critical=power(44%) energy=100
t=13315 A0 deposit critical=power(44%) energy=100
t=13488 A1 gather critical=power(41%) energy=100
t=13509 A1 gather critical=power(40%) energy=100
t=13516 A0 gather critical=power(40%) energy=100
t=13535 A0 gather critical=power(40%) energy=100
t=13554 A0 gather critical=power(40%) energy=99
t=13573 A0 gather critical=power(39%) energy=99
t=13750 A1 noop critical=power(36%) energy=91
t=13755 A1 process critical=power(36%) energy=92
t=13786 A1 deposit critical=power(36%) energy=96
t=13789 A1 process critical=power(42%) energy=96
t=13820 A0 noop critical=power(41%) energy=90
t=13821 A1 deposit critical=power(41%) energy=100
t=13827 A0 process critical=power(43%) energy=91
t=13858 A0 deposit critical=power(43%) energy=95
t=13863 A0 process critical=power(45%) energy=96
t=13894 A0 deposit critical=power(44%) energy=100
t=13899 A0 process critical=power(46%) energy=100
t=13931 A0 deposit critical=power(46%) energy=100
t=13937 A0 process critical=power(47%) energy=100
t=13972 A0 deposit critical=power(47%) energy=100
t=14023 A1 gather critical=power(48%) energy=100
t=14041 A1 gather critical=power(48%) energy=100
t=14059 A1 gather critical=power(47%) energy=99
t=14078 A1 gather critical=power(47%) energy=99
t=14168 A0 gather critical=power(46%) energy=100
t=14326 A1 noop critical=power(43%) energy=91
t=14329 A1 process critical=power(43%) energy=91
t=14361 A1 deposit critical=power(42%) energy=95
t=14365 A1 process critical=power(44%) energy=96
t=14397 A1 deposit critical=power(44%) energy=100
t=14401 A1 process critical=power(46%) energy=100
t=14406 A0 noop critical=power(46%) energy=91
t=14408 A0 process critical=power(46%) energy=91
t=14433 A1 deposit critical=power(45%) energy=100
t=14438 A1 process critical=power(47%) energy=100
t=14444 A0 deposit critical=power(47%) energy=96
t=14471 A1 deposit critical=power(49%) energy=100
t=14638 A0 gather critical=power(48%) energy=100
t=14658 A0 gather critical=power(48%) energy=100
t=14745 A1 gather critical=power(46%) energy=100
t=14761 A1 gather critical=power(46%) energy=99
t=14779 A1 gather critical=power(46%) energy=99
t=14799 A1 gather critical=power(45%) energy=98
t=14897 A0 noop critical=power(44%) energy=90
t=14902 A0 process critical=power(44%) energy=91
t=14934 A0 deposit critical=power(43%) energy=95
t=14939 A0 process critical=power(45%) energy=96
t=14977 A0 deposit critical=power(44%) energy=100
t=15170 A1 noop critical=power(43%) energy=90
t=15176 A1 process critical=power(43%) energy=91
t=15180 A0 gather critical=power(43%) energy=100
t=15197 A0 gather critical=power(43%) energy=100
t=15213 A1 deposit critical=power(43%) energy=96
t=15218 A0 gather critical=power(42%) energy=99
t=15225 A1 process critical=power(42%) energy=98
t=15258 A1 deposit critical=power(42%) energy=100
t=15267 A1 process critical=power(42%) energy=100
t=15300 A1 deposit critical=power(41%) energy=100
t=15303 A1 process critical=power(41%) energy=100
t=15340 A1 deposit critical=power(40%) energy=100
t=15456 A0 noop critical=power(39%) energy=90
t=15460 A0 process critical=power(38%) energy=91
t=15493 A0 deposit critical=power(38%) energy=95
t=15494 A0 process critical=power(40%) energy=95
t=15525 A0 deposit critical=power(39%) energy=99
t=15527 A0 process critical=power(41%) energy=99
t=15539 A1 gather critical=power(41%) energy=100
t=15560 A1 gather critical=power(41%) energy=100
t=15563 A0 deposit critical=power(41%) energy=100
t=15578 A1 gather critical=power(43%) energy=99
t=15767 A0 gather critical=power(39%) energy=100
t=15819 A1 noop critical=power(39%) energy=90
t=15824 A1 process critical=power(38%) energy=91
t=15858 A1 deposit critical=power(38%) energy=96
t=15865 A1 process critical=power(40%) energy=97
t=15901 A1 deposit critical=power(39%) energy=100
t=15910 A1 process critical=power(41%) energy=100
t=15942 A1 deposit critical=power(41%) energy=100
t=16001 A0 noop critical=power(42%) energy=90
t=16006 A0 process critical=power(41%) energy=91
t=16040 A0 deposit critical=power(41%) energy=95
t=16138 A1 gather critical=power(41%) energy=100
t=16315 A0 gather critical=power(38%) energy=100
t=16334 A0 gather critical=power(38%) energy=99
t=16355 A0 gather critical=power(38%) energy=99
t=16373 A1 noop critical=power(37%) energy=90
t=16378 A0 gather critical=power(37%) energy=98
t=16382 A1 process critical=power(37%) energy=92
t=16416 A1 deposit critical=power(37%) energy=96
t=16614 A1 gather critical=power(36%) energy=100
t=16633 A1 gather critical=power(35%) energy=100
t=16650 A1 gather critical=power(35%) energy=99
t=16669 A1 gather critical=power(35%) energy=99
t=16756 A0 noop critical=power(33%) energy=91
t=16762 A0 process critical=power(33%) energy=92
t=16793 A0 deposit critical=power(33%) energy=96
t=16798 A0 process critical=power(33%) energy=97
t=16830 A0 deposit critical=power(32%) energy=100
t=16833 A0 process critical=power(32%) energy=100
t=16865 A0 deposit critical=power(31%) energy=100
t=16868 A0 process critical=power(31%) energy=100
t=16901 A0 deposit critical=power(31%) energy=100
t=16911 A1 noop critical=power(31%) energy=90
t=16915 A1 process critical=power(31%) energy=91
t=16950 A1 deposit critical=power(30%) energy=95
t=16952 A1 process critical=power(32%) energy=96
t=16984 A1 deposit critical=power(31%) energy=100
t=16988 A1 process critical=power(33%) energy=100
t=17019 A1 deposit critical=power(33%) energy=100
t=17021 A1 process critical=power(35%) energy=100
t=17053 A1 deposit critical=power(34%) energy=100
t=17097 A0 gather critical=power(36%) energy=100
t=17248 A1 gather critical=power(33%) energy=100
t=17265 A1 gather critical=power(33%) energy=100
t=17284 A1 gather critical=power(33%) energy=99
t=17302 A1 gather critical=power(32%) energy=99
t=17333 A0 noop critical=power(32%) energy=90
t=17338 A0 process critical=power(32%) energy=91
t=17369 A0 deposit critical=power(31%) energy=95
t=17546 A1 noop critical=power(30%) energy=90
t=17555 A1 process critical=power(30%) energy=92
t=17563 A0 gather critical=power(30%) energy=100
t=17581 A0 gather critical=power(30%) energy=100
t=17592 A1 deposit critical=power(29%) energy=96
t=17594 A1 process critical=power(31%) energy=97
t=17598 A0 gather critical=power(31%) energy=99
t=17616 A0 gather critical=power(31%) energy=99
t=17625 A1 deposit critical=power(31%) energy=100
t=17630 A1 process critical=power(33%) energy=100
t=17662 A1 deposit critical=power(32%) energy=100
t=17666 A1 process critical=power(34%) energy=100
t=17699 A1 deposit critical=power(34%) energy=100
t=17861 A0 noop critical=power(33%) energy=91
t=17865 A0 process critical=power(33%) energy=91
t=17897 A0 deposit critical=power(32%) energy=95
t=17902 A0 process critical=biofilter(34%) energy=96
t=17935 A0 deposit critical=biofilter(33%) energy=100
t=17937 A0 process critical=biofilter(33%) energy=100
t=17970 A0 deposit critical=biofilter(33%) energy=100
t=17971 A0 process critical=biofilter(33%) energy=100
t=17973 A1 gather critical=biofilter(33%) energy=100
t=17990 A1 gather critical=biofilter(33%) energy=99
