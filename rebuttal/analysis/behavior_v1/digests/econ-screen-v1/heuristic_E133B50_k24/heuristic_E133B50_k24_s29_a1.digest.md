## H. HEADER
t=0-18000 unit_id=econ-screen-v1/heuristic_E133B50_k24/s29_a1 controller=heuristic condition=heuristic_E133B50_k24 config=econ_m133_b50_1x arm=k24 K=24 jitter_cv=0.5 seed=29
t=0-18000 outcome=win survival=18000/18000 realized_gap=34.71 cv=0.98 dispatches=519 log_steps=450 deposits(bin)=136
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=7761 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=35 P=21 B=15 (OBS t=2003) I=100.0
t=3600 20% T=27 P=8 B=28 (OBS t=3508) I=100.0
t=5400 30% T=23 P=28 B=23 (OBS t=5500) I=100.0
t=7200 40% T=23 P=19 B=20 (OBS t=7005) I=100.0
t=9000 50% T=19 P=16 B=23 (OBS t=9013) I=100.0
t=10800 60% T=20 P=11 B=19 (OBS t=11004) I=100.0
t=12600 70% T=12 P=15 B=15 (OBS t=12512) I=100.0
t=14400 80% T=11 P=10 B=11 (OBS t=14512) I=100.0
t=16200 90% T=7 P=7 B=7 (OBS t=16009) I=100.0
t=18000 100% T=3 P=5 B=3 (OBS t=18012) I=100.0
t=1512 power first <= 25% (controller critical= readout)
t=3892 power first <= 10% (controller critical= readout)
t=12482 thermal first <= 25% (controller critical= readout)
t=15785 thermal first <= 10% (controller critical= readout)
t=16819 power first <= 0% (controller critical= readout)
t=17101 biofilter first <= 25% (controller critical= readout)
t=17101 biofilter first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-961 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 196t in 4 spans
t=961-1956 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 304t in 5 spans
t=1956-3237 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 372t in 5 spans
t=3237-4267 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 298t in 5 spans
t=4267-5365 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 283t in 5 spans
t=5365-6385 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 271t in 3 spans
t=6385-7265 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 173t in 4 spans
t=7265-8453 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 277t in 4 spans
t=8453-9333 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 217t in 4 spans
t=9333-10367 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 345t in 5 spans
t=10367-11508 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 364t in 5 spans
t=11508-12560 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 291t in 4 spans
t=12560-13514 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 296t in 5 spans
t=13514-14462 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 182t in 4 spans
t=14462-15446 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 293t in 5 spans
t=15446-16390 A0.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 293t in 5 spans
t=16390-17305 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 217t in 4 spans
t=17305-18008 A0.C18 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'T': 20, 'P': 40, 'B/T': 12} mean_cycle=999t idle=4672t (26.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 2, 'gather': 72, 'noop': 17, 'process': 68, 'deposit': 68}
t=34-795 A1.C1 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 79t in 2 spans
t=795-1999 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 307t in 5 spans
t=1999-3303 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 431t in 5 spans
t=3303-4320 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 284t in 4 spans
t=4320-5415 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 301t in 5 spans
t=5415-6421 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 234t in 4 spans
t=6421-7002 A1.C7 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 67t in 1 spans
t=7002-7946 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 187t in 5 spans
t=7946-9217 A1.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 210t in 3 spans
t=9217-10339 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 403t in 5 spans
t=10339-11430 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 322t in 5 spans
t=11430-12470 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 249t in 3 spans
t=12470-13372 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 240t in 4 spans
t=13372-14290 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 217t in 5 spans
t=14290-15299 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 331t in 4 spans
t=15299-16235 A1.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 310t in 5 spans
t=16235-17146 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 224t in 4 spans
t=17146-18008 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 167t in 3 spans
t=0-18000 A1 SUMMARY cycles=18 gathers/trip={1: 1, 3: 1, 4: 16} zone_lanes={'T': 19, 'B/T': 12, 'P': 37} mean_cycle=999t idle=4563t (25.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 68, 'noop': 18, 'process': 68, 'deposit': 68}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=16819 E.2 power at 0% (offline) per controller critical= readout | agents: A0 route>Z0 move, A1 Z0 noop
t=18008 E.3 end of metrics log outcome=win
t=17645-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17645 A1 noop critical=power(7%) energy=91
t=17697 A0 gather critical=power(6%) energy=98
t=17702 A1 process critical=power(6%) energy=100
t=17765 A1 deposit critical=power(5%) energy=100
t=17800 A1 process critical=biofilter(6%) energy=100
t=17841 A1 deposit critical=biofilter(6%) energy=100
t=17872 A1 process critical=biofilter(6%) energy=100
t=17907 A1 deposit critical=biofilter(6%) energy=100
t=17919 A1 process critical=biofilter(6%) energy=100
t=17982 A1 deposit critical=biofilter(5%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=45 {'move_to': 2, 'gather': 15, 'noop': 4, 'process': 13, 'deposit': 11} bin_action_starts=36 | per-agent A0:24 A1:21
t=1800-3600 log_steps=39 {'deposit': 12, 'process': 10, 'gather': 15, 'noop': 2} bin_action_starts=32 | per-agent A0:20 A1:19
t=3600-5400 log_steps=45 {'gather': 9, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=32 | per-agent A0:22 A1:23
t=5400-7200 log_steps=42 {'gather': 13, 'noop': 4, 'process': 13, 'deposit': 12} bin_action_starts=33 | per-agent A0:25 A1:17
t=7200-9000 log_steps=41 {'gather': 16, 'deposit': 11, 'noop': 4, 'process': 10} bin_action_starts=33 | per-agent A0:19 A1:22
t=9000-10800 log_steps=46 {'process': 14, 'deposit': 14, 'gather': 16, 'noop': 2} bin_action_starts=38 | per-agent A0:25 A1:21
t=10800-12600 log_steps=44 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 8} bin_action_starts=30 | per-agent A0:22 A1:22
t=12600-14400 log_steps=51 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 15} bin_action_starts=39 | per-agent A0:25 A1:26
t=14400-16200 log_steps=50 {'deposit': 15, 'gather': 16, 'noop': 4, 'process': 15} bin_action_starts=38 | per-agent A0:24 A1:26
t=16200-18000 log_steps=47 {'deposit': 14, 'process': 13, 'gather': 16, 'noop': 3, 'move_to': 1} bin_action_starts=37 | per-agent A0:21 A1:26
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 4000:1 5000:2 6000:2 7000:1 8000:1 9000:1 12000:1 13000:1 14000:1 15000:2 16000:1 17000:5
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 17/140

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=14 A1 move_to critical=thermal(40%) energy=100
t=192 A0 gather critical=thermal(38%) energy=100
t=224 A1 gather critical=thermal(38%) energy=100
t=250 A0 gather critical=thermal(38%) energy=99
t=285 A1 gather critical=thermal(37%) energy=99
t=320 A0 gather critical=thermal(37%) energy=98
t=344 A1 gather critical=thermal(37%) energy=98
t=358 A0 gather critical=thermal(36%) energy=97
t=571 A1 noop critical=thermal(34%) energy=91
t=586 A1 process critical=thermal(34%) energy=94
t=602 A0 noop critical=thermal(34%) energy=92
t=625 A0 process critical=thermal(34%) energy=95
t=631 A1 deposit critical=thermal(34%) energy=100
t=666 A1 process critical=biofilter(37%) energy=100
t=670 A0 deposit critical=biofilter(37%) energy=100
t=692 A0 process critical=biofilter(37%) energy=100
t=717 A1 deposit critical=biofilter(37%) energy=100
t=725 A1 process critical=biofilter(37%) energy=100
t=742 A0 deposit critical=biofilter(37%) energy=100
t=756 A0 process critical=biofilter(37%) energy=100
t=765 A1 deposit critical=biofilter(36%) energy=100
t=822 A0 deposit critical=biofilter(36%) energy=100
t=862 A0 process critical=power(36%) energy=100
t=911 A0 deposit critical=power(35%) energy=100
t=1047 A1 gather critical=power(33%) energy=100
t=1080 A1 gather critical=power(32%) energy=99
t=1111 A1 gather critical=power(32%) energy=99
t=1129 A1 gather critical=power(31%) energy=98
t=1144 A0 gather critical=power(31%) energy=100
t=1192 A0 gather critical=power(30%) energy=100
t=1235 A0 gather critical=power(30%) energy=99
t=1255 A0 gather critical=power(29%) energy=99
t=1512 A0 noop critical=power(25%) energy=90
t=1552 A1 noop critical=power(25%) energy=93
t=1598 A0 process critical=power(24%) energy=100
t=1645 A1 process critical=power(23%) energy=100
t=1663 A0 deposit critical=power(23%) energy=100
t=1684 A0 process critical=power(28%) energy=100
t=1688 A1 deposit critical=power(28%) energy=100
t=1711 A1 process critical=power(28%) energy=100
t=1736 A0 deposit critical=power(28%) energy=100
t=1743 A0 process critical=biofilter(32%) energy=100
t=1749 A1 deposit critical=biofilter(32%) energy=100
t=1787 A1 process critical=biofilter(32%) energy=100
t=1806 A0 deposit critical=biofilter(32%) energy=100
t=1837 A0 process critical=biofilter(32%) energy=100
t=1861 A1 deposit critical=biofilter(31%) energy=100
t=1877 A1 process critical=biofilter(31%) energy=100
t=1904 A0 deposit critical=biofilter(31%) energy=100
t=1961 A1 deposit critical=biofilter(31%) energy=100
t=2219 A0 gather critical=biofilter(30%) energy=100
t=2254 A1 gather critical=biofilter(30%) energy=100
t=2293 A0 gather critical=biofilter(29%) energy=99
t=2303 A1 gather critical=biofilter(29%) energy=99
t=2312 A0 gather critical=biofilter(29%) energy=99
t=2321 A1 gather critical=biofilter(29%) energy=99
t=2336 A0 gather critical=biofilter(29%) energy=98
t=2355 A1 gather critical=biofilter(29%) energy=98
t=2725 A0 noop critical=biofilter(27%) energy=91
t=2732 A1 noop critical=biofilter(27%) energy=91
t=2759 A0 process critical=biofilter(27%) energy=96
t=2794 A1 process critical=biofilter(27%) energy=100
t=2818 A0 deposit critical=biofilter(27%) energy=100
t=2867 A0 process critical=power(27%) energy=100
t=2881 A1 deposit critical=power(27%) energy=100
t=2897 A1 process critical=power(26%) energy=100
t=2924 A0 deposit critical=power(26%) energy=100
t=2951 A0 process critical=power(26%) energy=100
t=3002 A1 deposit critical=power(25%) energy=100
t=3034 A0 deposit critical=power(24%) energy=100
t=3073 A1 process critical=power(24%) energy=100
t=3093 A0 process critical=power(23%) energy=100
t=3111 A1 deposit critical=power(23%) energy=100
t=3152 A1 process critical=power(22%) energy=100
t=3179 A0 deposit critical=power(22%) energy=100
t=3246 A1 deposit critical=power(21%) energy=100
t=3411 A0 gather critical=power(18%) energy=100
t=3449 A0 gather critical=power(17%) energy=100
t=3486 A1 gather critical=power(17%) energy=100
t=3495 A0 gather critical=power(17%) energy=99
t=3508 A1 gather critical=power(16%) energy=100
t=3539 A0 gather critical=power(16%) energy=99
t=3569 A1 gather critical=power(15%) energy=99
t=3617 A1 gather critical=power(15%) energy=99
t=3829 A0 noop critical=power(11%) energy=92
t=3870 A0 process critical=power(11%) energy=98
t=3892 A1 noop critical=power(10%) energy=90
t=3896 A1 process critical=power(10%) energy=91
t=3925 A0 deposit critical=power(10%) energy=100
t=3948 A0 process critical=power(15%) energy=100
t=3971 A1 deposit critical=power(15%) energy=100
t=4030 A1 process critical=power(20%) energy=100
t=4060 A0 deposit critical=power(19%) energy=100
t=4065 A1 deposit critical=power(25%) energy=100
t=4090 A0 process critical=power(31%) energy=100
t=4120 A1 process critical=power(30%) energy=100
t=4140 A0 deposit critical=power(30%) energy=100
t=4189 A0 process critical=power(35%) energy=100
t=4213 A1 deposit critical=power(35%) energy=100
t=4226 A1 process critical=power(41%) energy=100
t=4239 A0 deposit critical=power(40%) energy=100
t=4270 A1 deposit critical=power(46%) energy=100
t=4473 A0 gather critical=thermal(45%) energy=100
t=4510 A1 gather critical=thermal(45%) energy=100
t=4547 A0 gather critical=thermal(45%) energy=100
t=4556 A1 gather critical=thermal(44%) energy=99
t=4602 A0 gather critical=thermal(44%) energy=99
t=4628 A1 gather critical=thermal(44%) energy=98
t=4645 A0 gather critical=thermal(44%) energy=99
t=4678 A1 gather critical=thermal(43%) energy=97
t=4942 A0 noop critical=thermal(41%) energy=92
t=4974 A1 noop critical=thermal(40%) energy=95
t=4999 A0 process critical=thermal(40%) energy=100
t=5042 A1 process critical=power(39%) energy=100
t=5062 A0 deposit critical=power(39%) energy=100
t=5095 A0 process critical=thermal(39%) energy=100
t=5125 A1 deposit critical=thermal(39%) energy=100
t=5143 A0 deposit critical=thermal(43%) energy=100
t=5144 A1 process critical=thermal(43%) energy=100
t=5167 A0 process critical=thermal(42%) energy=100
t=5200 A1 deposit critical=thermal(42%) energy=100
t=5207 A0 deposit critical=thermal(44%) energy=100
t=5232 A1 process critical=thermal(44%) energy=100
t=5273 A0 process critical=thermal(43%) energy=100
t=5287 A1 deposit critical=thermal(43%) energy=100
t=5313 A1 process critical=thermal(45%) energy=100
t=5339 A0 deposit critical=thermal(45%) energy=100
t=5379 A1 deposit critical=thermal(44%) energy=100
t=5515 A0 gather critical=thermal(45%) energy=100
t=5535 A0 gather critical=thermal(45%) energy=99
t=5557 A1 gather critical=thermal(44%) energy=100
t=5599 A0 gather critical=thermal(44%) energy=98
t=5635 A1 gather critical=thermal(44%) energy=99
t=5672 A0 gather critical=thermal(43%) energy=97
t=5707 A1 gather critical=thermal(43%) energy=98
t=5760 A1 gather critical=thermal(42%) energy=97
t=5934 A0 noop critical=thermal(41%) energy=92
t=5951 A0 process critical=thermal(40%) energy=94
t=6040 A1 noop critical=thermal(40%) energy=98
t=6065 A0 deposit critical=thermal(39%) energy=100
t=6081 A1 process critical=thermal(41%) energy=100
t=6088 A0 process critical=thermal(41%) energy=100
t=6115 A1 deposit critical=thermal(41%) energy=100
t=6118 A1 process critical=thermal(43%) energy=100
t=6128 A0 deposit critical=thermal(43%) energy=100
t=6141 A0 process critical=biofilter(44%) energy=100
t=6163 A1 deposit critical=biofilter(44%) energy=100
t=6192 A1 process critical=biofilter(44%) energy=100
t=6213 A0 deposit critical=biofilter(43%) energy=100
t=6218 A0 process critical=biofilter(43%) energy=100
t=6241 A1 deposit critical=biofilter(43%) energy=100
t=6248 A1 process critical=biofilter(43%) energy=100
t=6287 A0 deposit critical=power(43%) energy=100
t=6320 A1 deposit critical=power(42%) energy=100
t=6558 A0 gather critical=power(38%) energy=100
t=6576 A0 gather critical=power(38%) energy=100
t=6610 A1 gather critical=power(38%) energy=100
t=6636 A0 gather critical=power(37%) energy=99
t=6672 A0 gather critical=power(37%) energy=99
t=6870 A1 noop critical=power(33%) energy=90
t=6885 A1 process critical=power(33%) energy=92
t=6947 A0 noop critical=power(32%) energy=93
t=6948 A1 deposit critical=power(32%) energy=100
t=6952 A0 process critical=power(38%) energy=93
t=7005 A0 deposit critical=power(37%) energy=100
t=7049 A0 process critical=biofilter(40%) energy=100
t=7091 A0 deposit critical=biofilter(39%) energy=100
t=7123 A0 process critical=biofilter(39%) energy=100
t=7161 A0 deposit critical=biofilter(39%) energy=100
t=7180 A0 process critical=biofilter(39%) energy=100
t=7215 A1 gather critical=biofilter(39%) energy=100
t=7225 A0 deposit critical=biofilter(39%) energy=100
t=7281 A1 gather critical=biofilter(39%) energy=100
t=7308 A1 gather critical=biofilter(38%) energy=99
t=7337 A1 gather critical=biofilter(38%) energy=99
t=7519 A0 gather critical=biofilter(37%) energy=100
t=7540 A0 gather critical=biofilter(37%) energy=99
t=7579 A0 gather critical=biofilter(37%) energy=99
t=7596 A0 gather critical=biofilter(37%) energy=98
t=7619 A1 noop critical=biofilter(37%) energy=91
t=7650 A1 process critical=biofilter(37%) energy=96
t=7698 A1 deposit critical=biofilter(37%) energy=100
t=7707 A1 process critical=biofilter(37%) energy=100
t=7764 A1 deposit critical=biofilter(36%) energy=100
t=7793 A1 process critical=biofilter(36%) energy=100
t=7853 A1 deposit critical=biofilter(36%) energy=100
t=7871 A1 process critical=biofilter(36%) energy=100
t=7923 A1 deposit critical=biofilter(36%) energy=100
t=8015 A0 noop critical=biofilter(35%) energy=95
t=8048 A0 process critical=biofilter(35%) energy=100
t=8087 A0 deposit critical=biofilter(35%) energy=100
t=8099 A0 process critical=thermal(35%) energy=100
t=8163 A0 deposit critical=thermal(34%) energy=100
t=8184 A0 process critical=thermal(34%) energy=100
t=8217 A1 gather critical=thermal(34%) energy=100
t=8241 A0 deposit critical=thermal(34%) energy=100
t=8260 A1 gather critical=thermal(33%) energy=99
t=8294 A0 process critical=thermal(33%) energy=100
t=8299 A1 gather critical=thermal(33%) energy=99
t=8353 A0 deposit critical=thermal(32%) energy=100
t=8390 A1 gather critical=thermal(32%) energy=98
t=8616 A0 gather critical=thermal(30%) energy=100
t=8661 A0 gather critical=thermal(29%) energy=99
t=8685 A0 gather critical=thermal(29%) energy=98
t=8731 A0 gather critical=thermal(29%) energy=97
t=8844 A1 noop critical=thermal(28%) energy=96
t=8845 A1 process critical=thermal(28%) energy=96
t=8880 A1 deposit critical=thermal(27%) energy=100
t=8907 A1 process critical=thermal(33%) energy=100
t=8958 A0 noop critical=thermal(32%) energy=91
t=8978 A1 deposit critical=thermal(32%) energy=100
t=9013 A0 process critical=power(32%) energy=99
t=9019 A1 process critical=power(32%) energy=100
t=9045 A0 deposit critical=power(32%) energy=100
t=9061 A0 process critical=power(31%) energy=100
t=9093 A1 deposit critical=power(31%) energy=100
t=9111 A0 deposit critical=power(31%) energy=100
t=9145 A1 process critical=power(30%) energy=100
t=9160 A0 process critical=power(30%) energy=100
t=9176 A1 deposit critical=power(30%) energy=100
t=9231 A0 deposit critical=power(29%) energy=100
t=9253 A0 process critical=power(28%) energy=100
t=9290 A0 deposit critical=power(28%) energy=100
t=9419 A1 gather critical=power(26%) energy=100
t=9437 A1 gather critical=power(25%) energy=100
t=9474 A1 gather critical=power(25%) energy=99
t=9515 A1 gather critical=power(24%) energy=99
t=9548 A0 gather critical=power(23%) energy=100
t=9579 A0 gather critical=power(23%) energy=100
t=9609 A0 gather critical=power(22%) energy=99
t=9632 A0 gather critical=power(22%) energy=99
t=9796 A1 noop critical=power(19%) energy=92
t=9827 A1 process critical=power(19%) energy=97
t=9882 A0 noop critical=power(18%) energy=91
t=9925 A1 deposit critical=power(17%) energy=100
t=9965 A0 process critical=power(23%) energy=100
t=10012 A1 process critical=power(22%) energy=100
t=10039 A0 deposit critical=power(21%) energy=100
t=10043 A0 process critical=power(23%) energy=100
t=10099 A1 deposit critical=power(22%) energy=100
t=10120 A0 deposit critical=power(26%) energy=100
t=10146 A1 process critical=power(28%) energy=100
t=10169 A0 process critical=power(27%) energy=100
t=10189 A1 deposit critical=power(27%) energy=100
t=10218 A1 process critical=power(28%) energy=100
t=10221 A0 deposit critical=power(28%) energy=100
t=10256 A0 process critical=power(30%) energy=100
t=10287 A1 deposit critical=power(29%) energy=100
t=10297 A0 deposit critical=power(31%) energy=100
t=10537 A1 gather critical=power(29%) energy=100
t=10569 A0 gather critical=power(29%) energy=100
t=10602 A1 gather critical=power(28%) energy=100
t=10638 A0 gather critical=power(28%) energy=100
t=10653 A1 gather critical=power(27%) energy=99
t=10691 A0 gather critical=power(27%) energy=99
t=10716 A1 gather critical=power(26%) energy=99
t=10733 A0 gather critical=power(26%) energy=99
t=10968 A1 noop critical=power(22%) energy=91
t=11004 A0 noop critical=power(22%) energy=92
t=11042 A1 process critical=power(21%) energy=100
t=11068 A0 process critical=power(20%) energy=100
t=11093 A1 deposit critical=power(20%) energy=100
t=11121 A1 process critical=power(24%) energy=100
t=11130 A0 deposit critical=power(23%) energy=100
t=11150 A0 process critical=power(25%) energy=100
t=11191 A1 deposit critical=power(24%) energy=100
t=11221 A0 deposit critical=power(26%) energy=100
t=11260 A1 process critical=power(27%) energy=100
t=11280 A0 process critical=power(27%) energy=100
t=11298 A1 deposit critical=power(27%) energy=100
t=11334 A1 process critical=power(28%) energy=100
t=11348 A0 deposit critical=power(28%) energy=100
t=11383 A0 process critical=power(29%) energy=100
t=11406 A1 deposit critical=power(29%) energy=100
t=11433 A0 deposit critical=power(31%) energy=100
t=11632 A1 gather critical=power(29%) energy=100
t=11660 A1 gather critical=power(29%) energy=100
t=11681 A0 gather critical=power(28%) energy=100
t=11693 A1 gather critical=power(28%) energy=99
t=11715 A0 gather critical=power(28%) energy=100
t=11756 A1 gather critical=power(27%) energy=99
t=11793 A0 gather critical=power(27%) energy=99
t=11843 A0 gather critical=power(26%) energy=99
t=12045 A1 noop critical=power(22%) energy=90
t=12058 A1 process critical=power(22%) energy=92
t=12094 A1 deposit critical=power(22%) energy=97
t=12114 A0 noop critical=power(25%) energy=92
t=12116 A1 process critical=power(25%) energy=100
t=12129 A0 process critical=power(25%) energy=94
t=12150 A1 deposit critical=power(25%) energy=100
t=12169 A1 process critical=power(26%) energy=100
t=12203 A0 deposit critical=power(26%) energy=100
t=12218 A1 deposit critical=power(28%) energy=100
t=12247 A0 process critical=thermal(28%) energy=100
t=12282 A1 process critical=thermal(27%) energy=100
t=12310 A0 deposit critical=thermal(27%) energy=100
t=12352 A0 process critical=thermal(26%) energy=100
t=12385 A1 deposit critical=thermal(26%) energy=100
t=12425 A0 deposit critical=thermal(26%) energy=100
t=12482 A0 process critical=thermal(25%) energy=100
t=12526 A0 deposit critical=thermal(25%) energy=100
t=12626 A1 gather critical=thermal(24%) energy=100
t=12658 A1 gather critical=thermal(23%) energy=99
t=12677 A1 gather critical=thermal(23%) energy=98
t=12699 A1 gather critical=thermal(23%) energy=97
t=12725 A0 gather critical=thermal(23%) energy=100
t=12774 A0 gather critical=thermal(22%) energy=99
t=12792 A0 gather critical=thermal(22%) energy=98
t=12821 A0 gather critical=thermal(22%) energy=97
t=12969 A1 noop critical=thermal(20%) energy=92
t=12992 A1 process critical=thermal(20%) energy=96
t=13029 A1 deposit critical=thermal(20%) energy=100
t=13053 A1 process critical=thermal(23%) energy=100
t=13078 A0 noop critical=thermal(23%) energy=93
t=13114 A0 process critical=thermal(23%) energy=99
t=13122 A1 deposit critical=thermal(23%) energy=100
t=13135 A1 process critical=power(23%) energy=100
t=13152 A0 deposit critical=power(22%) energy=100
t=13169 A0 process critical=power(22%) energy=100
t=13191 A1 deposit critical=power(22%) energy=100
t=13213 A1 process critical=power(21%) energy=100
t=13247 A0 deposit critical=power(21%) energy=100
t=13296 A1 deposit critical=power(20%) energy=100
t=13328 A0 process critical=power(19%) energy=100
t=13389 A0 deposit critical=power(18%) energy=100
t=13413 A0 process critical=power(18%) energy=100
t=13453 A0 deposit critical=power(17%) energy=100
t=13551 A1 gather critical=power(16%) energy=100
t=13577 A1 gather critical=power(15%) energy=100
t=13612 A1 gather critical=power(15%) energy=99
t=13630 A1 gather critical=power(14%) energy=99
t=13722 A0 gather critical=power(13%) energy=100
t=13744 A0 gather critical=power(13%) energy=100
t=13781 A0 gather critical=power(12%) energy=99
t=13823 A0 gather critical=power(11%) energy=99
t=13933 A1 noop critical=power(10%) energy=93
t=13959 A1 process critical=power(9%) energy=97
t=14004 A1 deposit critical=power(8%) energy=100
t=14037 A1 process critical=power(14%) energy=100
t=14077 A1 deposit critical=power(13%) energy=100
t=14098 A1 process critical=power(15%) energy=100
t=14120 A0 noop critical=power(14%) energy=93
t=14156 A0 process critical=power(14%) energy=98
t=14171 A1 deposit critical=power(14%) energy=100
t=14199 A1 process critical=power(15%) energy=100
t=14215 A0 deposit critical=power(15%) energy=100
t=14239 A0 process critical=power(16%) energy=100
t=14256 A1 deposit critical=power(16%) energy=100
t=14287 A0 deposit critical=power(18%) energy=100
t=14316 A0 process critical=power(19%) energy=100
t=14359 A0 deposit critical=power(19%) energy=100
t=14366 A0 process critical=power(20%) energy=100
t=14408 A0 deposit critical=power(20%) energy=100
t=14469 A1 gather critical=power(21%) energy=100
t=14487 A1 gather critical=power(20%) energy=100
t=14512 A1 gather critical=power(20%) energy=99
t=14531 A1 gather critical=power(20%) energy=99
t=14654 A0 gather critical=power(18%) energy=100
t=14683 A0 gather critical=power(17%) energy=100
t=14700 A0 gather critical=power(17%) energy=99
t=14730 A0 gather critical=power(16%) energy=99
t=14810 A1 noop critical=power(15%) energy=93
t=14828 A1 process critical=power(15%) energy=96
t=14875 A1 deposit critical=power(14%) energy=100
t=14915 A1 process critical=power(17%) energy=100
t=14951 A1 deposit critical=power(17%) energy=100
t=14973 A1 process critical=thermal(18%) energy=100
t=15013 A0 noop critical=power(18%) energy=92
t=15053 A1 deposit critical=power(17%) energy=100
t=15068 A0 process critical=thermal(17%) energy=100
t=15108 A1 process critical=thermal(17%) energy=100
t=15130 A0 deposit critical=thermal(17%) energy=100
t=15149 A0 process critical=thermal(17%) energy=100
t=15205 A1 deposit critical=thermal(16%) energy=100
t=15241 A0 deposit critical=thermal(16%) energy=100
t=15299 A0 process critical=thermal(15%) energy=100
t=15338 A0 deposit critical=thermal(15%) energy=100
t=15366 A0 process critical=thermal(14%) energy=100
t=15400 A0 deposit critical=thermal(14%) energy=100
t=15455 A1 gather critical=thermal(13%) energy=100
t=15483 A1 gather critical=thermal(13%) energy=99
t=15516 A1 gather critical=thermal(13%) energy=98
t=15553 A1 gather critical=thermal(12%) energy=97
t=15608 A0 gather critical=thermal(12%) energy=100
t=15648 A0 gather critical=thermal(12%) energy=99
t=15673 A0 gather critical=thermal(11%) energy=98
t=15711 A0 gather critical=thermal(11%) energy=97
t=15785 A1 noop critical=thermal(10%) energy=91
t=15822 A1 process critical=thermal(10%) energy=97
t=15880 A1 deposit critical=thermal(9%) energy=100
t=15907 A1 process critical=thermal(13%) energy=100
t=15957 A0 noop critical=thermal(12%) energy=92
t=15975 A1 deposit critical=thermal(12%) energy=100
t=16009 A0 process critical=power(13%) energy=99
t=16030 A1 process critical=power(13%) energy=100
t=16054 A0 deposit critical=power(13%) energy=100
t=16071 A0 process critical=power(12%) energy=100
t=16072 A1 deposit critical=power(12%) energy=100
t=16096 A1 process critical=power(12%) energy=100
t=16129 A0 deposit critical=power(11%) energy=100
t=16168 A1 deposit critical=power(11%) energy=100
t=16188 A0 process critical=power(11%) energy=100
t=16271 A0 deposit critical=power(9%) energy=100
t=16296 A0 process critical=power(9%) energy=100
t=16332 A0 deposit critical=power(8%) energy=100
t=16415 A1 gather critical=power(7%) energy=100
t=16432 A1 gather critical=power(7%) energy=100
t=16461 A1 gather critical=power(6%) energy=99
t=16503 A1 gather critical=power(5%) energy=99
t=16568 A0 gather critical=power(4%) energy=100
t=16595 A0 gather critical=power(4%) energy=100
t=16621 A0 gather critical=power(3%) energy=99
t=16667 A0 gather critical=power(3%) energy=99
t=16766 A1 noop critical=power(1%) energy=91
t=16782 A1 process critical=power(1%) energy=93
t=16819 A1 deposit critical=power(0%) energy=98
t=16842 A1 process critical=power(6%) energy=100
t=16880 A1 deposit critical=power(5%) energy=100
t=16908 A1 process critical=power(7%) energy=100
t=16940 A0 noop critical=power(6%) energy=93
t=16957 A1 deposit critical=power(6%) energy=100
t=16995 A0 process critical=power(7%) energy=100
t=17012 A1 process critical=power(7%) energy=100
t=17045 A0 deposit critical=power(6%) energy=100
t=17079 A1 deposit critical=power(8%) energy=100
t=17101 A0 process critical=biofilter(9%) energy=100
t=17152 A0 deposit critical=power(9%) energy=100
t=17172 A0 process critical=biofilter(9%) energy=100
t=17209 A0 deposit critical=biofilter(9%) energy=100
t=17210 A0 process critical=biofilter(9%) energy=100
t=17263 A0 deposit critical=biofilter(9%) energy=100
t=17285 A0 move_to critical=biofilter(8%) energy=100
t=17318 A1 gather critical=biofilter(8%) energy=100
t=17351 A1 gather critical=biofilter(8%) energy=100
t=17370 A1 gather critical=biofilter(8%) energy=99
t=17390 A1 gather critical=biofilter(8%) energy=99
t=17556 A0 gather critical=biofilter(7%) energy=100
t=17580 A0 gather critical=biofilter(7%) energy=99
t=17603 A0 gather critical=biofilter(7%) energy=99
t=17645 A1 noop critical=power(7%) energy=91
t=17697 A0 gather critical=power(6%) energy=98
t=17702 A1 process critical=power(6%) energy=100
t=17765 A1 deposit critical=power(5%) energy=100
t=17800 A1 process critical=biofilter(6%) energy=100
t=17841 A1 deposit critical=biofilter(6%) energy=100
t=17872 A1 process critical=biofilter(6%) energy=100
t=17907 A1 deposit critical=biofilter(6%) energy=100
t=17919 A1 process critical=biofilter(6%) energy=100
t=17982 A1 deposit critical=biofilter(5%) energy=100
