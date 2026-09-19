## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k20/s11_a1 controller=heuristic condition=heuristic_E133B50_k20 config=econ_m133_b50_1x arm=k20 K=20 jitter_cv=0.5 seed=11
t=0-18000 outcome=win survival=18000/18000 realized_gap=31.16 cv=1.04 dispatches=578 log_steps=500 deposits(bin)=150
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8501 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=29 B=15 (OBS t=2025) I=100.0
t=3600 20% T=16 P=20 B=28 (OBS t=3529) I=100.0
t=5400 30% T=15 P=28 B=23 (OBS t=5524) I=100.0
t=7200 40% T=23 P=15 B=20 (OBS t=7026) I=100.0
t=9000 50% T=15 P=15 B=31 (OBS t=9015) I=100.0
t=10800 60% T=12 P=13 B=27 (OBS t=11014) I=100.0
t=12600 70% T=12 P=8 B=23 (OBS t=12517) I=100.0
t=14400 80% T=9 P=7 B=19 (OBS t=14508) I=100.0
t=16200 90% T=6 P=4 B=15 (OBS t=16004) I=100.0
t=18000 100% T=1 P=2 B=11 (OBS t=18012) I=85.4
t=1518 power first <= 25% (controller critical= readout)
t=10949 thermal first <= 25% (controller critical= readout)
t=13997 power first <= 10% (controller critical= readout)
t=16961 power first <= 0% (controller critical= readout)
t=17246 thermal first <= 10% (controller critical= readout)
t=17953 thermal first <= 0% (controller critical= readout)
t=16952 integrity first < 100 (99.90)
t=17097 integrity floor 85.40
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-941 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 185t in 3 spans
t=941-2007 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 349t in 5 spans
t=2007-3214 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 256t in 4 spans
t=3214-4109 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 190t in 3 spans
t=4109-5046 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 209t in 5 spans
t=5046-5822 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 142t in 3 spans
t=5822-6542 A0.C7 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 148t in 3 spans
t=6542-7398 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 179t in 3 spans
t=7398-8387 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 98t in 3 spans
t=8387-9315 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 252t in 5 spans
t=9315-10268 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 135t in 2 spans
t=10268-11185 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 204t in 5 spans
t=11185-11923 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 87t in 3 spans
t=11923-12801 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 135t in 3 spans
t=12801-13670 A0.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 157t in 3 spans
t=13670-14581 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 227t in 5 spans
t=14581-15548 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 275t in 5 spans
t=15548-16415 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 202t in 4 spans
t=16415-17404 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 206t in 4 spans
t=17404-18001 A0.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x1 | deposit x1
t=0-18000 A0 SUMMARY cycles=20 gathers/trip={3: 1, 4: 19} zone_lanes={'T': 35, 'P': 36, 'B/T': 8} mean_cycle=899t idle=3636t (20.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 79, 'noop': 20, 'process': 76, 'deposit': 76}
t=29-977 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 244t in 5 spans
t=977-2067 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 348t in 5 spans
t=2067-3258 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 261t in 5 spans
t=3258-4138 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 207t in 4 spans
t=4138-5096 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 258t in 5 spans
t=5096-5912 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 163t in 4 spans
t=5912-6739 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 222t in 5 spans
t=6739-7652 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 245t in 5 spans
t=7652-8780 A1.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 212t in 3 spans
t=8780-9619 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 213t in 5 spans
t=9619-10487 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 95t in 3 spans
t=10487-11306 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 217t in 5 spans
t=11306-12147 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 135t in 4 spans
t=12147-13055 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 182t in 4 spans
t=13055-13789 A1.C15 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 167t in 3 spans
t=13789-14678 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 193t in 4 spans
t=14678-15605 A1.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 302t in 5 spans
t=15605-16454 A1.C18 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 188t in 4 spans
t=16454-17435 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 186t in 3 spans
t=17435-18001 A1.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x1
t=0-18000 A1 SUMMARY cycles=20 gathers/trip={3: 2, 4: 18} zone_lanes={'T': 35, 'P': 35, 'B/T': 8} mean_cycle=899t idle=4038t (22.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 78, 'noop': 20, 'process': 75, 'deposit': 74}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=16952-17097 E.2 integrity 100.0->85.4 (declining)
t=16961 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=17953 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 process, A1 Z0 move
t=18001 E.5 end of metrics log outcome=win
t=17618-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17618 A0 gather critical=thermal(4%) energy=98
t=17635 A1 gather critical=thermal(4%) energy=99
t=17664 A0 gather critical=thermal(3%) energy=97
t=17672 A1 gather critical=thermal(3%) energy=98
t=17721 A1 gather critical=thermal(3%) energy=97
t=17917 A0 noop critical=thermal(1%) energy=93
t=17940 A0 process critical=thermal(1%) energy=97
t=17953 A1 noop critical=thermal(0%) energy=92
t=17959 A1 process critical=thermal(0%) energy=93
t=17983 A0 deposit critical=thermal(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=46 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 13, 'deposit': 11} bin_action_starts=37 | per-agent A0:24 A1:22
t=1800-3600 log_steps=42 {'deposit': 13, 'process': 11, 'gather': 16, 'noop': 2} bin_action_starts=35 | per-agent A0:20 A1:22
t=3600-5400 log_steps=52 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=54 {'noop': 5, 'process': 17, 'deposit': 17, 'gather': 15} bin_action_starts=40 | per-agent A0:28 A1:26
t=7200-9000 log_steps=48 {'process': 15, 'deposit': 15, 'noop': 4, 'gather': 14} bin_action_starts=36 | per-agent A0:24 A1:24
t=9000-10800 log_steps=51 {'gather': 18, 'process': 15, 'deposit': 15, 'noop': 3} bin_action_starts=42 | per-agent A0:23 A1:28
t=10800-12600 log_steps=56 {'noop': 5, 'process': 18, 'deposit': 17, 'gather': 16} bin_action_starts=42 | per-agent A0:30 A1:26
t=12600-14400 log_steps=54 {'deposit': 17, 'process': 17, 'noop': 5, 'gather': 15} bin_action_starts=40 | per-agent A0:28 A1:26
t=14400-16200 log_steps=48 {'process': 15, 'deposit': 14, 'gather': 15, 'noop': 4} bin_action_starts=38 | per-agent A0:24 A1:24
t=16200-18000 log_steps=49 {'deposit': 15, 'process': 14, 'gather': 16, 'noop': 4} bin_action_starts=38 | per-agent A0:25 A1:24
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:1 4000:1 6000:1 7000:1 8000:1 9000:1 10000:3 11000:1 12000:1 13000:1 14000:1 15000:9 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 20/157

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=9 A1 move_to critical=thermal(40%) energy=100
t=168 A0 gather critical=thermal(38%) energy=100
t=175 A1 gather critical=thermal(38%) energy=100
t=202 A0 gather critical=thermal(38%) energy=99
t=227 A1 gather critical=thermal(38%) energy=99
t=262 A0 gather critical=thermal(37%) energy=98
t=292 A1 gather critical=thermal(37%) energy=98
t=311 A0 gather critical=thermal(37%) energy=97
t=328 A1 gather critical=thermal(37%) energy=97
t=571 A0 noop critical=thermal(34%) energy=91
t=593 A1 noop critical=thermal(34%) energy=91
t=595 A0 process critical=thermal(34%) energy=94
t=622 A1 process critical=thermal(34%) energy=96
t=628 A0 deposit critical=thermal(34%) energy=98
t=646 A0 process critical=biofilter(37%) energy=100
t=671 A1 deposit critical=biofilter(37%) energy=100
t=683 A1 process critical=biofilter(37%) energy=100
t=705 A0 deposit critical=biofilter(37%) energy=100
t=758 A0 process critical=biofilter(37%) energy=100
t=778 A1 deposit critical=biofilter(36%) energy=100
t=806 A1 process critical=biofilter(36%) energy=100
t=813 A0 deposit critical=biofilter(36%) energy=100
t=830 A0 process critical=biofilter(36%) energy=100
t=857 A1 deposit critical=power(36%) energy=100
t=876 A1 process critical=power(36%) energy=100
t=900 A0 deposit critical=power(35%) energy=100
t=931 A1 deposit critical=power(35%) energy=100
t=1114 A0 gather critical=power(32%) energy=100
t=1144 A0 gather critical=power(31%) energy=100
t=1163 A1 gather critical=power(31%) energy=100
t=1196 A0 gather critical=power(30%) energy=99
t=1222 A1 gather critical=power(30%) energy=100
t=1243 A0 gather critical=power(30%) energy=99
t=1255 A1 gather critical=power(29%) energy=99
t=1308 A1 gather critical=power(29%) energy=99
t=1518 A0 noop critical=power(25%) energy=92
t=1544 A0 process critical=power(25%) energy=95
t=1579 A1 noop critical=power(24%) energy=92
t=1609 A0 deposit critical=power(24%) energy=100
t=1640 A1 process critical=power(29%) energy=100
t=1668 A0 process critical=power(29%) energy=100
t=1695 A1 deposit critical=power(28%) energy=100
t=1717 A1 process critical=biofilter(32%) energy=100
t=1745 A0 deposit critical=biofilter(32%) energy=100
t=1783 A0 process critical=biofilter(32%) energy=100
t=1800 A1 deposit critical=biofilter(32%) energy=100
t=1813 A1 process critical=biofilter(32%) energy=100
t=1853 A0 deposit critical=biofilter(31%) energy=100
t=1875 A1 deposit critical=biofilter(31%) energy=100
t=1905 A0 process critical=biofilter(31%) energy=100
t=1934 A1 process critical=biofilter(31%) energy=100
t=1943 A0 deposit critical=biofilter(31%) energy=100
t=2025 A1 deposit critical=biofilter(31%) energy=100
t=2263 A0 gather critical=biofilter(30%) energy=100
t=2303 A0 gather critical=biofilter(29%) energy=99
t=2334 A1 gather critical=biofilter(29%) energy=100
t=2351 A0 gather critical=biofilter(29%) energy=99
t=2353 A1 gather critical=biofilter(29%) energy=99
t=2386 A0 gather critical=biofilter(29%) energy=98
t=2411 A1 gather critical=biofilter(29%) energy=99
t=2456 A1 gather critical=biofilter(29%) energy=98
t=2799 A0 noop critical=biofilter(27%) energy=91
t=2818 A0 process critical=biofilter(27%) energy=94
t=2857 A1 noop critical=biofilter(27%) energy=95
t=2870 A0 deposit critical=biofilter(27%) energy=100
t=2885 A1 process critical=biofilter(31%) energy=99
t=2912 A0 process critical=biofilter(31%) energy=100
t=2946 A1 deposit critical=biofilter(30%) energy=100
t=2973 A0 deposit critical=biofilter(34%) energy=100
t=2996 A1 process critical=thermal(38%) energy=100
t=2998 A0 process critical=thermal(38%) energy=100
t=3040 A1 deposit critical=thermal(38%) energy=100
t=3066 A0 deposit critical=thermal(37%) energy=100
t=3083 A1 process critical=thermal(37%) energy=100
t=3111 A0 process critical=thermal(37%) energy=100
t=3132 A1 deposit critical=thermal(37%) energy=100
t=3149 A1 process critical=thermal(37%) energy=100
t=3170 A0 deposit critical=thermal(36%) energy=100
t=3223 A1 deposit critical=thermal(36%) energy=100
t=3366 A0 gather critical=thermal(34%) energy=100
t=3396 A0 gather critical=thermal(34%) energy=99
t=3418 A1 gather critical=thermal(34%) energy=100
t=3460 A0 gather critical=thermal(33%) energy=98
t=3482 A1 gather critical=thermal(33%) energy=99
t=3494 A0 gather critical=thermal(33%) energy=97
t=3529 A1 gather critical=thermal(33%) energy=98
t=3555 A1 gather critical=thermal(32%) energy=97
t=3761 A0 noop critical=thermal(30%) energy=92
t=3762 A0 process critical=thermal(30%) energy=93
t=3773 A1 noop critical=thermal(30%) energy=90
t=3805 A1 process critical=thermal(30%) energy=95
t=3841 A0 deposit critical=thermal(30%) energy=100
t=3849 A1 deposit critical=thermal(34%) energy=100
t=3854 A0 process critical=power(35%) energy=100
t=3883 A1 process critical=power(34%) energy=100
t=3912 A0 deposit critical=power(34%) energy=100
t=3922 A0 process critical=power(34%) energy=100
t=3935 A1 deposit critical=power(33%) energy=100
t=3948 A1 process critical=power(33%) energy=100
t=3956 A0 deposit critical=power(33%) energy=100
t=3969 A0 process critical=power(33%) energy=100
t=4002 A1 deposit critical=power(32%) energy=100
t=4029 A0 deposit critical=power(32%) energy=100
t=4070 A1 process critical=power(31%) energy=100
t=4108 A1 deposit critical=power(31%) energy=100
t=4291 A0 gather critical=power(28%) energy=100
t=4325 A1 gather critical=power(27%) energy=100
t=4341 A0 gather critical=power(27%) energy=100
t=4350 A1 gather critical=power(27%) energy=100
t=4358 A0 gather critical=power(27%) energy=99
t=4378 A1 gather critical=power(26%) energy=99
t=4400 A0 gather critical=power(26%) energy=99
t=4415 A1 gather critical=power(26%) energy=99
t=4697 A0 noop critical=power(21%) energy=93
t=4698 A1 noop critical=power(21%) energy=90
t=4725 A0 process critical=power(21%) energy=98
t=4738 A1 process critical=power(20%) energy=96
t=4766 A0 deposit critical=power(20%) energy=100
t=4794 A0 process critical=power(25%) energy=100
t=4823 A1 deposit critical=power(25%) energy=100
t=4853 A1 process critical=power(30%) energy=100
t=4856 A0 deposit critical=power(30%) energy=100
t=4870 A0 process critical=power(36%) energy=100
t=4890 A1 deposit critical=power(36%) energy=100
t=4916 A1 process critical=thermal(37%) energy=100
t=4928 A0 deposit critical=thermal(37%) energy=100
t=4950 A0 process critical=thermal(37%) energy=100
t=4972 A1 deposit critical=thermal(36%) energy=100
t=5002 A1 process critical=thermal(36%) energy=100
t=5014 A0 deposit critical=thermal(36%) energy=100
t=5038 A1 deposit critical=thermal(36%) energy=100
t=5191 A0 gather critical=thermal(34%) energy=100
t=5209 A0 gather critical=thermal(34%) energy=99
t=5226 A0 gather critical=thermal(34%) energy=98
t=5247 A1 gather critical=thermal(34%) energy=100
t=5284 A0 gather critical=thermal(33%) energy=97
t=5309 A1 gather critical=thermal(33%) energy=99
t=5348 A1 gather critical=thermal(33%) energy=98
t=5369 A1 gather critical=thermal(32%) energy=97
t=5524 A0 noop critical=thermal(31%) energy=90
t=5525 A0 process critical=thermal(31%) energy=90
t=5556 A0 deposit critical=thermal(30%) energy=94
t=5570 A0 process critical=thermal(32%) energy=96
t=5591 A1 noop critical=thermal(32%) energy=91
t=5622 A1 process critical=thermal(32%) energy=95
t=5643 A0 deposit critical=thermal(32%) energy=100
t=5662 A0 process critical=thermal(33%) energy=100
t=5676 A1 deposit critical=thermal(33%) energy=100
t=5695 A1 process critical=thermal(35%) energy=100
t=5724 A0 deposit critical=thermal(35%) energy=100
t=5740 A0 process critical=thermal(37%) energy=100
t=5749 A1 deposit critical=thermal(37%) energy=100
t=5756 A1 process critical=thermal(38%) energy=100
t=5771 A0 deposit critical=thermal(38%) energy=100
t=5826 A1 deposit critical=thermal(40%) energy=100
t=5844 A1 process critical=thermal(42%) energy=100
t=5879 A1 deposit critical=thermal(41%) energy=100
t=5968 A0 gather critical=thermal(42%) energy=100
t=5997 A0 gather critical=thermal(42%) energy=99
t=6030 A0 gather critical=thermal(42%) energy=98
t=6068 A1 gather critical=thermal(41%) energy=100
t=6100 A1 gather critical=thermal(41%) energy=99
t=6131 A1 gather critical=thermal(41%) energy=98
t=6151 A1 gather critical=thermal(40%) energy=97
t=6281 A0 noop critical=thermal(39%) energy=91
t=6284 A0 process critical=thermal(39%) energy=92
t=6351 A0 deposit critical=thermal(38%) energy=100
t=6377 A1 noop critical=thermal(40%) energy=91
t=6390 A0 process critical=thermal(40%) energy=100
t=6419 A1 process critical=thermal(40%) energy=97
t=6444 A0 deposit critical=thermal(40%) energy=100
t=6448 A0 process critical=power(40%) energy=100
t=6463 A1 deposit critical=power(40%) energy=100
t=6481 A1 process critical=power(40%) energy=100
t=6501 A0 deposit critical=power(39%) energy=100
t=6539 A1 deposit critical=power(39%) energy=100
t=6561 A1 process critical=power(38%) energy=100
t=6621 A1 deposit critical=power(37%) energy=100
t=6645 A1 process critical=power(37%) energy=100
t=6691 A1 deposit critical=power(36%) energy=100
t=6726 A0 gather critical=power(36%) energy=100
t=6757 A0 gather critical=power(35%) energy=100
t=6773 A0 gather critical=power(35%) energy=99
t=6797 A0 gather critical=power(35%) energy=99
t=6922 A1 gather critical=power(32%) energy=100
t=6945 A1 gather critical=power(32%) energy=100
t=6972 A1 gather critical=power(32%) energy=99
t=6997 A1 gather critical=power(31%) energy=99
t=7058 A0 noop critical=power(30%) energy=93
t=7060 A0 process critical=power(30%) energy=93
t=7124 A0 deposit critical=power(29%) energy=100
t=7156 A0 process critical=power(35%) energy=100
t=7188 A0 deposit critical=power(34%) energy=100
t=7205 A0 process critical=biofilter(39%) energy=100
t=7248 A0 deposit critical=biofilter(39%) energy=100
t=7267 A1 noop critical=biofilter(39%) energy=92
t=7299 A0 process critical=biofilter(38%) energy=100
t=7317 A1 process critical=biofilter(38%) energy=100
t=7353 A0 deposit critical=biofilter(38%) energy=100
t=7362 A1 deposit critical=biofilter(38%) energy=100
t=7397 A1 process critical=biofilter(38%) energy=100
t=7442 A1 deposit critical=biofilter(38%) energy=100
t=7484 A1 process critical=biofilter(38%) energy=100
t=7517 A1 deposit critical=biofilter(37%) energy=100
t=7548 A1 process critical=biofilter(37%) energy=100
t=7603 A1 deposit critical=biofilter(37%) energy=100
t=7665 A0 gather critical=biofilter(37%) energy=100
t=7690 A0 gather critical=biofilter(37%) energy=99
t=7723 A0 gather critical=biofilter(36%) energy=99
t=7748 A0 gather critical=biofilter(36%) energy=98
t=7924 A1 gather critical=biofilter(36%) energy=100
t=7957 A1 gather critical=biofilter(35%) energy=99
t=7987 A1 gather critical=biofilter(35%) energy=99
t=8016 A1 gather critical=biofilter(35%) energy=98
t=8118 A0 noop critical=biofilter(35%) energy=91
t=8131 A0 process critical=biofilter(35%) energy=93
t=8172 A0 deposit critical=thermal(34%) energy=98
t=8191 A0 process critical=thermal(34%) energy=100
t=8249 A0 deposit critical=thermal(34%) energy=100
t=8261 A0 process critical=thermal(33%) energy=100
t=8300 A0 deposit critical=thermal(33%) energy=100
t=8309 A0 process critical=thermal(33%) energy=100
t=8348 A0 deposit critical=thermal(33%) energy=100
t=8396 A1 noop critical=thermal(32%) energy=91
t=8411 A1 process critical=thermal(32%) energy=93
t=8463 A1 deposit critical=thermal(31%) energy=100
t=8490 A1 process critical=thermal(31%) energy=100
t=8545 A0 gather critical=thermal(31%) energy=100
t=8569 A1 deposit critical=thermal(30%) energy=100
t=8586 A0 gather critical=thermal(30%) energy=99
t=8607 A1 process critical=thermal(30%) energy=100
t=8643 A0 gather critical=thermal(30%) energy=98
t=8663 A1 deposit critical=thermal(29%) energy=100
t=8688 A0 gather critical=thermal(29%) energy=97
t=8713 A1 process critical=thermal(29%) energy=100
t=8745 A1 deposit critical=thermal(29%) energy=100
t=8923 A0 noop critical=thermal(27%) energy=91
t=8928 A1 gather critical=thermal(27%) energy=100
t=8948 A0 process critical=thermal(27%) energy=95
t=8969 A1 gather critical=thermal(26%) energy=99
t=8993 A0 deposit critical=thermal(26%) energy=100
t=9015 A1 gather critical=thermal(30%) energy=98
t=9037 A0 process critical=thermal(30%) energy=100
t=9046 A1 gather critical=thermal(30%) energy=97
t=9077 A0 deposit critical=power(29%) energy=100
t=9095 A0 process critical=power(29%) energy=100
t=9144 A0 deposit critical=power(28%) energy=100
t=9180 A0 process critical=power(27%) energy=100
t=9223 A0 deposit critical=power(27%) energy=100
t=9266 A1 noop critical=power(26%) energy=92
t=9298 A1 process critical=power(26%) energy=96
t=9337 A1 deposit critical=power(25%) energy=100
t=9367 A1 process critical=power(24%) energy=100
t=9414 A1 deposit critical=power(24%) energy=100
t=9433 A1 process critical=power(23%) energy=100
t=9474 A1 deposit critical=power(23%) energy=100
t=9504 A1 process critical=power(22%) energy=100
t=9523 A0 gather critical=power(22%) energy=100
t=9555 A1 deposit critical=power(21%) energy=100
t=9581 A0 gather critical=power(21%) energy=100
t=9619 A0 gather critical=power(20%) energy=99
t=9653 A0 gather critical=power(20%) energy=99
t=9801 A1 gather critical=power(17%) energy=100
t=9843 A1 gather critical=power(17%) energy=100
t=9862 A1 gather critical=power(16%) energy=99
t=9889 A1 gather critical=power(16%) energy=99
t=9936 A0 noop critical=power(15%) energy=95
t=9958 A0 process critical=power(15%) energy=98
t=9993 A0 deposit critical=power(14%) energy=100
t=10012 A0 process critical=power(20%) energy=100
t=10071 A0 deposit critical=power(19%) energy=100
t=10100 A0 process critical=power(24%) energy=100
t=10132 A0 deposit critical=power(24%) energy=100
t=10141 A0 process critical=power(26%) energy=100
t=10208 A1 noop critical=power(25%) energy=96
t=10223 A0 deposit critical=power(24%) energy=100
t=10235 A1 process critical=power(26%) energy=100
t=10267 A1 deposit critical=power(26%) energy=100
t=10285 A1 process critical=power(27%) energy=100
t=10319 A1 deposit critical=power(27%) energy=100
t=10339 A1 process critical=power(28%) energy=100
t=10380 A1 deposit critical=power(28%) energy=100
t=10400 A1 process critical=power(29%) energy=100
t=10437 A1 deposit critical=power(29%) energy=100
t=10493 A0 gather critical=thermal(29%) energy=100
t=10515 A0 gather critical=thermal(29%) energy=100
t=10532 A0 gather critical=thermal(29%) energy=99
t=10555 A0 gather critical=thermal(28%) energy=99
t=10642 A1 gather critical=power(27%) energy=100
t=10675 A1 gather critical=power(27%) energy=99
t=10692 A1 gather critical=power(27%) energy=98
t=10726 A1 gather critical=power(26%) energy=97
t=10841 A0 noop critical=power(24%) energy=96
t=10867 A0 process critical=power(24%) energy=100
t=10923 A0 deposit critical=power(23%) energy=100
t=10949 A1 noop critical=thermal(25%) energy=91
t=10979 A0 process critical=thermal(24%) energy=100
t=10996 A1 process critical=thermal(24%) energy=98
t=11014 A0 deposit critical=thermal(24%) energy=100
t=11044 A0 process critical=thermal(24%) energy=100
t=11060 A1 deposit critical=thermal(23%) energy=100
t=11067 A1 process critical=thermal(25%) energy=100
t=11085 A0 deposit critical=thermal(25%) energy=100
t=11100 A0 process critical=thermal(25%) energy=100
t=11126 A1 deposit critical=thermal(25%) energy=100
t=11139 A1 process critical=thermal(27%) energy=100
t=11148 A0 deposit critical=thermal(27%) energy=100
t=11201 A1 deposit critical=thermal(26%) energy=100
t=11221 A1 process critical=thermal(28%) energy=100
t=11263 A1 deposit critical=power(27%) energy=100
t=11349 A0 gather critical=power(26%) energy=100
t=11387 A0 gather critical=power(25%) energy=99
t=11407 A0 gather critical=power(25%) energy=98
t=11424 A0 gather critical=power(25%) energy=97
t=11486 A1 gather critical=power(24%) energy=100
t=11525 A1 gather critical=power(23%) energy=100
t=11555 A1 gather critical=power(23%) energy=99
t=11590 A1 gather critical=power(22%) energy=99
t=11672 A0 noop critical=power(21%) energy=92
t=11681 A0 process critical=power(20%) energy=93
t=11719 A0 deposit critical=power(20%) energy=98
t=11737 A0 process critical=power(20%) energy=100
t=11770 A0 deposit critical=power(19%) energy=100
t=11782 A0 process critical=power(19%) energy=100
t=11815 A0 deposit critical=power(18%) energy=100
t=11838 A0 process critical=power(18%) energy=100
t=11853 A1 noop critical=power(18%) energy=92
t=11872 A1 process critical=power(17%) energy=94
t=11878 A0 deposit critical=power(17%) energy=100
t=11916 A1 deposit critical=power(17%) energy=100
t=11938 A1 process critical=power(20%) energy=100
t=11986 A1 deposit critical=power(19%) energy=100
t=11994 A1 process critical=power(21%) energy=100
t=12039 A1 deposit critical=power(21%) energy=100
t=12059 A1 process critical=power(22%) energy=100
t=12091 A1 deposit critical=power(22%) energy=100
t=12161 A0 gather critical=power(23%) energy=100
t=12184 A0 gather critical=power(22%) energy=100
t=12205 A0 gather critical=power(22%) energy=99
t=12231 A0 gather critical=power(21%) energy=99
t=12328 A1 gather critical=power(20%) energy=100
t=12376 A1 gather critical=power(19%) energy=100
t=12414 A1 gather critical=power(18%) energy=99
t=12447 A1 gather critical=power(18%) energy=99
t=12487 A0 noop critical=power(17%) energy=91
t=12517 A0 process critical=power(17%) energy=96
t=12551 A0 deposit critical=power(16%) energy=100
t=12567 A0 process critical=power(20%) energy=100
t=12619 A0 deposit critical=power(19%) energy=100
t=12647 A0 process critical=power(21%) energy=100
t=12682 A0 deposit critical=power(20%) energy=100
t=12710 A1 noop critical=power(22%) energy=93
t=12732 A0 process critical=power(21%) energy=100
t=12761 A1 process critical=power(21%) energy=100
t=12780 A0 deposit critical=power(20%) energy=100
t=12806 A1 deposit critical=thermal(22%) energy=100
t=12828 A1 process critical=thermal(22%) energy=100
t=12860 A1 deposit critical=thermal(21%) energy=100
t=12881 A1 process critical=thermal(21%) energy=100
t=12931 A1 deposit critical=thermal(21%) energy=100
t=12955 A1 process critical=thermal(20%) energy=100
t=12966 A0 gather critical=thermal(20%) energy=100
t=12984 A0 gather critical=thermal(20%) energy=99
t=13015 A1 deposit critical=thermal(20%) energy=100
t=13034 A0 gather critical=thermal(20%) energy=98
t=13070 A0 gather critical=thermal(19%) energy=97
t=13209 A1 gather critical=thermal(18%) energy=100
t=13226 A1 gather critical=thermal(18%) energy=99
t=13259 A1 gather critical=thermal(17%) energy=98
t=13332 A0 noop critical=thermal(17%) energy=95
t=13359 A0 process critical=thermal(16%) energy=99
t=13401 A0 deposit critical=thermal(16%) energy=100
t=13406 A0 process critical=thermal(18%) energy=100
t=13450 A0 deposit critical=thermal(18%) energy=100
t=13460 A0 process critical=power(19%) energy=100
t=13493 A1 noop critical=power(19%) energy=94
t=13510 A0 deposit critical=power(18%) energy=100
t=13534 A1 process critical=power(18%) energy=100
t=13551 A0 process critical=power(18%) energy=100
t=13599 A1 deposit critical=power(17%) energy=100
t=13607 A0 deposit critical=power(17%) energy=100
t=13636 A1 process critical=power(16%) energy=100
t=13673 A1 deposit critical=power(16%) energy=100
t=13685 A1 process critical=power(16%) energy=100
t=13730 A1 deposit critical=power(15%) energy=100
t=13844 A0 gather critical=power(13%) energy=100
t=13871 A0 gather critical=power(13%) energy=100
t=13909 A0 gather critical=power(12%) energy=99
t=13933 A0 gather critical=power(12%) energy=99
t=13965 A1 gather critical=power(11%) energy=100
t=13997 A1 gather critical=power(10%) energy=100
t=14024 A1 gather critical=power(10%) energy=99
t=14061 A1 gather critical=power(9%) energy=99
t=14214 A0 noop critical=power(7%) energy=90
t=14248 A0 process critical=power(6%) energy=95
t=14286 A0 deposit critical=power(6%) energy=100
t=14303 A0 process critical=power(11%) energy=100
t=14321 A1 noop critical=power(11%) energy=90
t=14345 A1 process critical=power(11%) energy=94
t=14367 A0 deposit critical=power(10%) energy=100
t=14385 A0 process critical=power(12%) energy=100
t=14386 A1 deposit critical=power(12%) energy=99
t=14418 A1 process critical=power(14%) energy=100
t=14445 A0 deposit critical=power(13%) energy=100
t=14475 A0 process critical=power(15%) energy=100
t=14508 A1 deposit critical=power(14%) energy=100
t=14524 A0 deposit critical=power(16%) energy=100
t=14538 A1 process critical=power(18%) energy=100
t=14598 A1 deposit critical=power(17%) energy=100
t=14601 A1 process critical=thermal(18%) energy=100
t=14632 A1 deposit critical=thermal(18%) energy=100
t=14755 A0 gather critical=thermal(16%) energy=100
t=14789 A0 gather critical=thermal(16%) energy=100
t=14831 A0 gather critical=thermal(16%) energy=99
t=14838 A1 gather critical=thermal(16%) energy=100
t=14869 A0 gather critical=thermal(15%) energy=99
t=14875 A1 gather critical=thermal(15%) energy=99
t=14908 A1 gather critical=thermal(15%) energy=98
t=14942 A1 gather critical=thermal(15%) energy=97
t=15133 A0 noop critical=power(12%) energy=90
t=15163 A1 noop critical=power(11%) energy=92
t=15176 A0 process critical=power(11%) energy=97
t=15222 A1 process critical=power(10%) energy=100
t=15250 A0 deposit critical=power(10%) energy=100
t=15273 A0 process critical=thermal(11%) energy=100
t=15304 A1 deposit critical=thermal(11%) energy=100
t=15334 A0 deposit critical=power(13%) energy=100
t=15355 A1 process critical=thermal(12%) energy=100
t=15369 A0 process critical=thermal(12%) energy=100
t=15399 A1 deposit critical=thermal(12%) energy=100
t=15423 A0 deposit critical=power(13%) energy=100
t=15424 A1 process critical=thermal(14%) energy=100
t=15433 A0 process critical=thermal(14%) energy=100
t=15458 A1 deposit critical=thermal(13%) energy=100
t=15479 A1 process critical=power(14%) energy=100
t=15502 A0 deposit critical=power(14%) energy=100
t=15549 A1 deposit critical=thermal(15%) energy=100
t=15693 A0 gather critical=power(13%) energy=100
t=15728 A0 gather critical=power(12%) energy=99
t=15775 A0 gather critical=power(11%) energy=98
t=15800 A1 gather critical=power(11%) energy=100
t=15810 A0 gather critical=power(11%) energy=97
t=15829 A1 gather critical=power(10%) energy=100
t=15898 A1 gather critical=power(9%) energy=99
t=16065 A0 noop critical=power(7%) energy=90
t=16073 A0 process critical=power(6%) energy=91
t=16106 A0 deposit critical=power(6%) energy=96
t=16156 A1 noop critical=power(5%) energy=93
t=16172 A0 process critical=power(5%) energy=100
t=16186 A1 process critical=power(5%) energy=97
t=16217 A0 deposit critical=power(4%) energy=100
t=16238 A1 deposit critical=power(4%) energy=100
t=16246 A0 process critical=power(8%) energy=100
t=16279 A1 process critical=power(7%) energy=100
t=16296 A0 deposit critical=power(7%) energy=100
t=16303 A0 process critical=power(7%) energy=100
t=16326 A1 deposit critical=power(6%) energy=100
t=16351 A1 process critical=power(8%) energy=100
t=16368 A0 deposit critical=power(8%) energy=100
t=16423 A1 deposit critical=power(7%) energy=100
t=16590 A0 gather critical=power(6%) energy=100
t=16610 A0 gather critical=power(6%) energy=100
t=16641 A1 gather critical=power(5%) energy=100
t=16646 A0 gather critical=power(5%) energy=99
t=16673 A1 gather critical=power(5%) energy=100
t=16697 A0 gather critical=power(4%) energy=99
t=16716 A1 gather critical=power(4%) energy=99
t=16741 A1 gather critical=power(3%) energy=99
t=16961 A0 noop critical=power(0%) energy=91
t=16969 A0 process critical=power(0%) energy=92
t=17016 A1 noop critical=power(0%) energy=94
t=17052 A1 process critical=power(0%) energy=100
t=17097 A0 deposit critical=power(0%) energy=100
t=17125 A0 process critical=power(4%) energy=100
t=17149 A1 deposit critical=power(3%) energy=100
t=17153 A1 process critical=power(5%) energy=100
t=17176 A0 deposit critical=power(5%) energy=100
t=17186 A0 process critical=power(7%) energy=100
t=17218 A1 deposit critical=power(6%) energy=100
t=17246 A0 deposit critical=thermal(8%) energy=100
t=17272 A1 process critical=thermal(7%) energy=100
t=17273 A0 process critical=thermal(7%) energy=100
t=17326 A1 deposit critical=thermal(7%) energy=100
t=17333 A0 deposit critical=thermal(7%) energy=100
t=17363 A1 process critical=thermal(6%) energy=100
t=17402 A1 deposit critical=thermal(6%) energy=100
t=17550 A0 gather critical=thermal(5%) energy=100
t=17578 A0 gather critical=thermal(4%) energy=99
t=17589 A1 gather critical=thermal(4%) energy=100
t=17618 A0 gather critical=thermal(4%) energy=98
t=17635 A1 gather critical=thermal(4%) energy=99
t=17664 A0 gather critical=thermal(3%) energy=97
t=17672 A1 gather critical=thermal(3%) energy=98
t=17721 A1 gather critical=thermal(3%) energy=97
t=17917 A0 noop critical=thermal(1%) energy=93
t=17940 A0 process critical=thermal(1%) energy=97
t=17953 A1 noop critical=thermal(0%) energy=92
t=17959 A1 process critical=thermal(0%) energy=93
t=17983 A0 deposit critical=thermal(0%) energy=100
