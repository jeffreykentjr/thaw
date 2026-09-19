## H. HEADER
t=0-13686 unit_id=econ-screen-v1/heuristic_E133B50_k32/s25_a1 controller=heuristic condition=heuristic_E133B50_k32 config=econ_m133_b50_1x arm=k32 K=32 jitter_cv=0.5 seed=25
t=0-13686 outcome=loss survival=13686/18000 realized_gap=41.53 cv=0.73 dispatches=330 log_steps=286 deposits(bin)=87
t=0-13686 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-13686 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-13686 digest_version=1.1 est_tokens=5345 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=8 B=15 (OBS t=2047) I=100.0
t=3600 20% T=16 P=20 B=12 (OBS t=3511) I=100.0
t=5400 30% T=15 P=4 B=23 (OBS t=5510) I=100.0
t=7200 40% T=10 P=15 B=20 (OBS t=7030) I=100.0
t=9000 50% T=10 P=11 B=15 (OBS t=9006) I=100.0
t=10800 60% T=8 P=5 B=11 (OBS t=11027) I=100.0
t=12600 70% T=0 P=3 B=7 (OBS t=12526) I=100.0
t=1558 power first <= 25% (controller critical= readout)
t=3159 biofilter first <= 25% (controller critical= readout)
t=4292 thermal first <= 25% (controller critical= readout)
t=5352 power first <= 10% (controller critical= readout)
t=11826 thermal first <= 10% (controller critical= readout)
t=12554 thermal first <= 0% (controller critical= readout)
t=12922 power first <= 0% (controller critical= readout)
t=12601 integrity first < 100 (99.90)
t=13686 integrity floor 0.00
t=13686 DEATH killing lane (last critical readout): power (0% at t=13666)

## T. TRIP/CYCLE TABLE
t=21-1365 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 507t in 4 spans
t=1365-2597 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 410t in 5 spans
t=2597-3943 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 326t in 3 spans
t=3943-4961 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 370t in 4 spans
t=4961-6166 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 454t in 5 spans
t=6166-7319 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 329t in 4 spans
t=7319-8476 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 420t in 5 spans
t=8476-9704 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 430t in 5 spans
t=9704-10941 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 416t in 5 spans
t=10941-12005 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 254t in 4 spans
t=12005-13446 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 360t in 5 spans
t=13446-13687 A0.C12 Z0>Z3 150t | gather x1 Z3(P)
t=0-13686 A0 SUMMARY cycles=12 gathers/trip={1: 1, 4: 11} zone_lanes={'T': 24, 'P': 17, 'B/T': 4} mean_cycle=1139t idle=4276t (31.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 45, 'noop': 11, 'process': 44, 'deposit': 44}
t=27-1402 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 498t in 5 spans
t=1402-2669 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 437t in 5 spans
t=2669-4096 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 370t in 4 spans
t=4096-5163 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 365t in 5 spans
t=5163-6499 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 485t in 5 spans
t=6499-7624 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 454t in 5 spans
t=7624-8857 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 462t in 5 spans
t=8857-10024 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 399t in 5 spans
t=10024-11262 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 394t in 5 spans
t=11262-12348 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 337t in 5 spans
t=12348-13532 A1.C11 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 366t in 4 spans
t=13532-13687 A1.C12 Z0>Z3 150t | ABORTED no gather
t=0-13686 A1 SUMMARY cycles=12 gathers/trip={0: 1, 3: 1, 4: 10} zone_lanes={'T': 19, 'P': 20, 'B/T': 4} mean_cycle=1138t idle=4567t (33.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 43, 'noop': 11, 'process': 43, 'deposit': 43}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=12554 E.2 thermal at 0% (offline) per controller critical= readout | agents: A0 route>Z0 move, A1 Z2 noop
t=12601-12840 E.3 integrity 100.0->75.8 (declining)
t=12922 E.4 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=12928-13686 E.5 integrity 75.8->0.0 (declining)
t=13687 E.6 end of metrics log outcome=loss
t=12840-13686 TERMINAL SEGMENT (last 15 logged steps):
t=12840 A0 deposit critical=thermal(0%) energy=92
t=12854 A1 noop critical=power(1%) energy=92
t=12875 A0 process critical=power(1%) energy=97
t=12922 A1 process critical=power(0%) energy=100
t=12971 A0 deposit critical=power(0%) energy=100
t=12996 A1 deposit critical=power(0%) energy=100
t=13036 A0 process critical=power(0%) energy=100
t=13055 A1 process critical=power(0%) energy=100
t=13190 A0 deposit critical=power(0%) energy=100
t=13225 A1 deposit critical=power(0%) energy=100
t=13266 A0 process critical=power(0%) energy=100
t=13309 A1 process critical=power(0%) energy=100
t=13388 A0 deposit critical=power(0%) energy=100
t=13481 A1 deposit critical=power(0%) energy=100
t=13666 A0 gather critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=35 {'move_to': 2, 'gather': 15, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=29 | per-agent A0:18 A1:17
t=1800-3600 log_steps=33 {'gather': 9, 'noop': 4, 'process': 11, 'deposit': 9} bin_action_starts=26 | per-agent A0:17 A1:16
t=3600-5400 log_steps=43 {'deposit': 15, 'process': 13, 'gather': 13, 'noop': 2} bin_action_starts=33 | per-agent A0:22 A1:21
t=5400-7200 log_steps=40 {'gather': 11, 'noop': 4, 'process': 13, 'deposit': 12} bin_action_starts=29 | per-agent A0:21 A1:19
t=7200-9000 log_steps=37 {'deposit': 12, 'process': 11, 'gather': 12, 'noop': 2} bin_action_starts=30 | per-agent A0:18 A1:19
t=9000-10800 log_steps=40 {'gather': 12, 'noop': 4, 'process': 13, 'deposit': 11} bin_action_starts=30 | per-agent A0:21 A1:19
t=10800-12600 log_steps=41 {'deposit': 13, 'process': 11, 'gather': 15, 'noop': 2} bin_action_starts=34 | per-agent A0:18 A1:23
t=12600-14400 log_steps=17 {'noop': 2, 'process': 7, 'deposit': 7, 'gather': 1} bin_action_starts=10 | per-agent A0:10 A1:7
t=0-13686 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 4000:1 6000:1 7000:1 8000:1 10000:1 11000:3 12000:1
t=0-13686 gathers in a zone not serving the critical lane at dispatch: 9/88

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=7 A1 move_to critical=thermal(40%) energy=100
t=174 A0 gather critical=thermal(38%) energy=100
t=190 A1 gather critical=thermal(38%) energy=100
t=260 A0 gather critical=thermal(37%) energy=99
t=302 A1 gather critical=thermal(37%) energy=99
t=334 A0 gather critical=thermal(37%) energy=98
t=380 A1 gather critical=thermal(36%) energy=98
t=393 A0 gather critical=thermal(36%) energy=97
t=435 A1 gather critical=thermal(36%) energy=97
t=697 A0 noop critical=thermal(33%) energy=93
t=718 A0 process critical=thermal(33%) energy=96
t=764 A1 noop critical=thermal(32%) energy=96
t=830 A0 deposit critical=thermal(32%) energy=100
t=888 A1 process critical=thermal(35%) energy=100
t=915 A0 process critical=thermal(35%) energy=100
t=942 A1 deposit critical=power(35%) energy=100
t=960 A1 process critical=power(34%) energy=100
t=984 A0 deposit critical=power(34%) energy=100
t=1020 A0 process critical=power(33%) energy=100
t=1061 A1 deposit critical=power(33%) energy=100
t=1087 A0 deposit critical=power(32%) energy=100
t=1120 A1 process critical=power(32%) energy=100
t=1134 A0 process critical=power(31%) energy=100
t=1159 A1 deposit critical=power(31%) energy=100
t=1214 A1 process critical=power(30%) energy=100
t=1269 A0 deposit critical=power(29%) energy=100
t=1311 A1 deposit critical=power(29%) energy=100
t=1558 A0 gather critical=power(24%) energy=100
t=1618 A1 gather critical=power(23%) energy=100
t=1660 A0 gather critical=power(23%) energy=100
t=1691 A1 gather critical=power(22%) energy=100
t=1728 A0 gather critical=power(22%) energy=99
t=1735 A1 gather critical=power(22%) energy=99
t=1783 A0 gather critical=power(21%) energy=99
t=1803 A1 gather critical=power(20%) energy=99
t=2047 A0 noop critical=power(16%) energy=90
t=2092 A1 noop critical=power(16%) energy=94
t=2144 A0 process critical=power(15%) energy=100
t=2158 A1 process critical=power(15%) energy=100
t=2192 A0 deposit critical=power(14%) energy=100
t=2233 A1 deposit critical=power(19%) energy=100
t=2280 A0 process critical=power(25%) energy=100
t=2307 A1 process critical=power(24%) energy=100
t=2349 A0 deposit critical=power(23%) energy=100
t=2399 A1 deposit critical=power(29%) energy=100
t=2416 A0 process critical=biofilter(29%) energy=100
t=2434 A1 process critical=biofilter(29%) energy=100
t=2453 A0 deposit critical=biofilter(29%) energy=100
t=2489 A0 process critical=biofilter(29%) energy=100
t=2503 A1 deposit critical=biofilter(28%) energy=100
t=2536 A1 process critical=biofilter(28%) energy=100
t=2561 A0 deposit critical=biofilter(28%) energy=100
t=2580 A1 deposit critical=biofilter(28%) energy=100
t=2866 A0 gather critical=biofilter(27%) energy=100
t=2891 A0 gather critical=biofilter(27%) energy=99
t=2949 A1 gather critical=biofilter(26%) energy=100
t=2984 A0 gather critical=biofilter(26%) energy=99
t=3016 A1 gather critical=biofilter(26%) energy=99
t=3056 A0 gather critical=biofilter(26%) energy=98
t=3096 A1 gather critical=biofilter(26%) energy=99
t=3159 A1 gather critical=biofilter(25%) energy=98
t=3455 A0 noop critical=biofilter(24%) energy=90
t=3456 A0 process critical=biofilter(24%) energy=90
t=3511 A0 deposit critical=biofilter(24%) energy=98
t=3540 A0 process critical=biofilter(28%) energy=100
t=3563 A1 noop critical=biofilter(28%) energy=93
t=3586 A1 process critical=biofilter(28%) energy=96
t=3627 A0 deposit critical=biofilter(27%) energy=100
t=3677 A1 deposit critical=biofilter(31%) energy=100
t=3721 A0 process critical=thermal(31%) energy=100
t=3749 A1 process critical=thermal(31%) energy=100
t=3770 A0 deposit critical=thermal(30%) energy=100
t=3772 A0 process critical=thermal(30%) energy=100
t=3794 A1 deposit critical=thermal(30%) energy=100
t=3834 A1 process critical=thermal(30%) energy=100
t=3860 A0 deposit critical=thermal(29%) energy=100
t=3971 A1 deposit critical=thermal(28%) energy=100
t=3999 A1 process critical=thermal(28%) energy=100
t=4040 A1 deposit critical=thermal(28%) energy=100
t=4096 A0 gather critical=thermal(27%) energy=100
t=4123 A0 gather critical=thermal(27%) energy=99
t=4158 A0 gather critical=thermal(26%) energy=98
t=4207 A0 gather critical=thermal(26%) energy=97
t=4292 A1 gather critical=thermal(25%) energy=100
t=4321 A1 gather critical=thermal(25%) energy=99
t=4366 A1 gather critical=thermal(24%) energy=98
t=4406 A1 gather critical=thermal(24%) energy=97
t=4428 A0 noop critical=thermal(24%) energy=90
t=4481 A0 process critical=thermal(23%) energy=98
t=4526 A0 deposit critical=thermal(23%) energy=100
t=4558 A0 process critical=power(23%) energy=100
t=4589 A0 deposit critical=power(23%) energy=100
t=4611 A0 process critical=power(22%) energy=100
t=4658 A1 noop critical=power(22%) energy=93
t=4707 A0 deposit critical=power(21%) energy=100
t=4745 A1 process critical=power(20%) energy=100
t=4765 A0 process critical=power(20%) energy=100
t=4812 A1 deposit critical=power(19%) energy=100
t=4840 A0 deposit critical=power(19%) energy=100
t=4885 A1 process critical=power(18%) energy=100
t=4959 A1 deposit critical=power(17%) energy=100
t=4987 A1 process critical=power(16%) energy=100
t=5024 A1 deposit critical=power(16%) energy=100
t=5063 A1 process critical=power(15%) energy=100
t=5097 A1 deposit critical=power(14%) energy=100
t=5190 A0 gather critical=power(13%) energy=100
t=5214 A0 gather critical=power(12%) energy=100
t=5245 A0 gather critical=power(12%) energy=99
t=5294 A0 gather critical=power(11%) energy=99
t=5352 A1 gather critical=power(10%) energy=100
t=5416 A1 gather critical=power(9%) energy=100
t=5483 A1 gather critical=power(8%) energy=99
t=5510 A1 gather critical=power(8%) energy=99
t=5572 A0 noop critical=power(7%) energy=92
t=5653 A0 process critical=power(5%) energy=100
t=5684 A0 deposit critical=power(5%) energy=100
t=5736 A0 process critical=power(10%) energy=100
t=5803 A0 deposit critical=power(9%) energy=100
t=5840 A0 process critical=power(14%) energy=100
t=5874 A1 noop critical=power(14%) energy=95
t=5879 A0 deposit critical=power(14%) energy=100
t=5951 A1 process critical=power(18%) energy=100
t=5998 A0 process critical=power(18%) energy=100
t=6036 A1 deposit critical=power(17%) energy=100
t=6071 A0 deposit critical=power(22%) energy=100
t=6120 A1 process critical=thermal(25%) energy=100
t=6185 A1 deposit critical=thermal(24%) energy=100
t=6231 A1 process critical=thermal(24%) energy=100
t=6277 A1 deposit critical=thermal(23%) energy=100
t=6330 A1 process critical=thermal(23%) energy=100
t=6350 A0 gather critical=thermal(23%) energy=100
t=6370 A1 deposit critical=thermal(22%) energy=100
t=6412 A0 gather critical=thermal(22%) energy=99
t=6542 A0 gather critical=thermal(21%) energy=98
t=6561 A0 gather critical=thermal(20%) energy=97
t=6641 A1 gather critical=thermal(20%) energy=100
t=6668 A1 gather critical=thermal(19%) energy=99
t=6709 A1 gather critical=thermal(19%) energy=98
t=6758 A1 gather critical=thermal(18%) energy=97
t=6846 A0 noop critical=thermal(18%) energy=94
t=6850 A0 process critical=thermal(18%) energy=94
t=6892 A0 deposit critical=thermal(17%) energy=100
t=6934 A0 process critical=thermal(19%) energy=100
t=6968 A0 deposit critical=thermal(18%) energy=100
t=6992 A0 process critical=thermal(20%) energy=100
t=7030 A1 noop critical=thermal(20%) energy=95
t=7079 A0 deposit critical=thermal(19%) energy=100
t=7080 A1 process critical=thermal(21%) energy=100
t=7134 A0 process critical=thermal(21%) energy=100
t=7196 A1 deposit critical=thermal(20%) energy=100
t=7241 A0 deposit critical=thermal(22%) energy=100
t=7265 A1 process critical=thermal(23%) energy=100
t=7334 A1 deposit critical=thermal(23%) energy=100
t=7401 A1 process critical=thermal(24%) energy=100
t=7440 A1 deposit critical=thermal(24%) energy=100
t=7487 A1 process critical=power(23%) energy=100
t=7537 A0 gather critical=power(22%) energy=100
t=7573 A1 deposit critical=power(22%) energy=100
t=7597 A0 gather critical=power(21%) energy=99
t=7627 A0 gather critical=power(21%) energy=98
t=7673 A0 gather critical=power(20%) energy=97
t=7830 A1 gather critical=power(18%) energy=100
t=7856 A1 gather critical=power(17%) energy=100
t=7883 A1 gather critical=power(17%) energy=99
t=7916 A0 noop critical=power(16%) energy=90
t=7956 A1 gather critical=power(16%) energy=99
t=7989 A0 process critical=power(15%) energy=100
t=8038 A0 deposit critical=power(14%) energy=100
t=8072 A0 process critical=power(14%) energy=100
t=8125 A0 deposit critical=power(13%) energy=100
t=8154 A0 process critical=power(12%) energy=100
t=8224 A0 deposit critical=power(11%) energy=100
t=8255 A1 noop critical=power(11%) energy=93
t=8301 A0 process critical=power(10%) energy=100
t=8365 A1 process critical=power(9%) energy=100
t=8403 A0 deposit critical=power(8%) energy=100
t=8423 A1 deposit critical=power(8%) energy=100
t=8476 A1 process critical=power(13%) energy=100
t=8548 A1 deposit critical=power(12%) energy=100
t=8569 A1 process critical=power(17%) energy=100
t=8611 A1 deposit critical=power(17%) energy=100
t=8648 A1 process critical=power(22%) energy=100
t=8706 A0 gather critical=power(21%) energy=100
t=8747 A1 deposit critical=power(21%) energy=100
t=8794 A0 gather critical=thermal(22%) energy=100
t=8863 A0 gather critical=thermal(21%) energy=99
t=8891 A0 gather critical=thermal(21%) energy=99
t=9006 A1 gather critical=thermal(20%) energy=100
t=9057 A1 gather critical=thermal(19%) energy=99
t=9086 A1 gather critical=thermal(19%) energy=98
t=9134 A0 noop critical=thermal(19%) energy=90
t=9181 A1 gather critical=thermal(18%) energy=97
t=9229 A0 process critical=thermal(18%) energy=100
t=9312 A0 deposit critical=thermal(17%) energy=100
t=9352 A0 process critical=thermal(16%) energy=100
t=9394 A0 deposit critical=thermal(16%) energy=100
t=9438 A0 process critical=thermal(16%) energy=100
t=9485 A1 noop critical=thermal(15%) energy=92
t=9514 A0 deposit critical=thermal(15%) energy=100
t=9547 A1 process critical=thermal(15%) energy=100
t=9570 A0 process critical=thermal(14%) energy=100
t=9603 A1 deposit critical=thermal(14%) energy=100
t=9617 A0 deposit critical=thermal(16%) energy=100
t=9652 A1 process critical=thermal(15%) energy=100
t=9714 A1 deposit critical=thermal(15%) energy=100
t=9779 A1 process critical=thermal(16%) energy=100
t=9836 A1 deposit critical=thermal(16%) energy=100
t=9880 A1 process critical=thermal(17%) energy=100
t=9900 A0 gather critical=thermal(17%) energy=100
t=9947 A1 deposit critical=thermal(17%) energy=100
t=9965 A0 gather critical=thermal(18%) energy=99
t=10039 A0 gather critical=power(17%) energy=98
t=10095 A0 gather critical=power(16%) energy=97
t=10235 A1 gather critical=power(14%) energy=100
t=10277 A1 gather critical=power(13%) energy=100
t=10327 A1 gather critical=power(13%) energy=99
t=10385 A0 noop critical=power(12%) energy=95
t=10420 A1 gather critical=power(11%) energy=99
t=10434 A0 process critical=power(11%) energy=100
t=10523 A0 deposit critical=power(9%) energy=100
t=10579 A0 process critical=power(9%) energy=100
t=10632 A0 deposit critical=power(8%) energy=100
t=10644 A0 process critical=power(7%) energy=100
t=10681 A0 deposit critical=power(7%) energy=100
t=10711 A0 process critical=power(6%) energy=100
t=10728 A1 noop critical=power(6%) energy=91
t=10789 A1 process critical=power(5%) energy=100
t=10819 A0 deposit critical=power(5%) energy=100
t=10884 A1 deposit critical=power(4%) energy=100
t=10924 A1 process critical=power(9%) energy=100
t=10968 A1 deposit critical=power(8%) energy=100
t=11027 A1 process critical=power(9%) energy=100
t=11072 A1 deposit critical=power(8%) energy=100
t=11091 A1 process critical=power(10%) energy=100
t=11140 A0 gather critical=power(9%) energy=100
t=11196 A1 deposit critical=power(8%) energy=100
t=11225 A0 gather critical=power(10%) energy=100
t=11255 A0 gather critical=power(9%) energy=99
t=11299 A0 gather critical=power(9%) energy=99
t=11446 A1 gather critical=power(6%) energy=100
t=11468 A1 gather critical=power(6%) energy=100
t=11519 A1 gather critical=power(5%) energy=99
t=11543 A1 gather critical=power(5%) energy=99
t=11591 A0 noop critical=power(4%) energy=93
t=11611 A0 process critical=power(4%) energy=96
t=11679 A0 deposit critical=power(2%) energy=100
t=11701 A0 process critical=power(6%) energy=100
t=11740 A0 deposit critical=power(5%) energy=100
t=11757 A0 process critical=power(7%) energy=100
t=11792 A0 deposit critical=power(7%) energy=100
t=11826 A0 process critical=thermal(8%) energy=100
t=11871 A1 noop critical=thermal(7%) energy=95
t=11910 A0 deposit critical=power(7%) energy=100
t=11980 A1 process critical=thermal(6%) energy=100
t=12035 A1 deposit critical=thermal(6%) energy=100
t=12036 A1 process critical=thermal(6%) energy=100
t=12078 A1 deposit critical=thermal(5%) energy=100
t=12098 A1 process critical=thermal(5%) energy=100
t=12143 A1 deposit critical=thermal(5%) energy=100
t=12181 A1 process critical=thermal(4%) energy=100
t=12207 A0 gather critical=thermal(4%) energy=100
t=12251 A1 deposit critical=thermal(3%) energy=100
t=12280 A0 gather critical=thermal(3%) energy=99
t=12398 A0 gather critical=thermal(2%) energy=98
t=12436 A0 gather critical=thermal(2%) energy=97
t=12491 A1 gather critical=thermal(1%) energy=100
t=12526 A1 gather critical=thermal(1%) energy=99
t=12554 A1 gather critical=thermal(0%) energy=98
t=12770 A0 noop critical=thermal(0%) energy=90
t=12807 A0 process critical=thermal(0%) energy=91
t=12840 A0 deposit critical=thermal(0%) energy=92
t=12854 A1 noop critical=power(1%) energy=92
t=12875 A0 process critical=power(1%) energy=97
t=12922 A1 process critical=power(0%) energy=100
t=12971 A0 deposit critical=power(0%) energy=100
t=12996 A1 deposit critical=power(0%) energy=100
t=13036 A0 process critical=power(0%) energy=100
t=13055 A1 process critical=power(0%) energy=100
t=13190 A0 deposit critical=power(0%) energy=100
t=13225 A1 deposit critical=power(0%) energy=100
t=13266 A0 process critical=power(0%) energy=100
t=13309 A1 process critical=power(0%) energy=100
t=13388 A0 deposit critical=power(0%) energy=100
t=13481 A1 deposit critical=power(0%) energy=100
t=13666 A0 gather critical=power(0%) energy=100
