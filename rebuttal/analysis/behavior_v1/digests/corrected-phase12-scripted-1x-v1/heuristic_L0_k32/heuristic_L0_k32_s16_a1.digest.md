## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k32/s16_a1 controller=heuristic condition=heuristic_L0_k32 config=level0_1x arm=k32 K=32 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=41.90 cv=0.88 dispatches=429 log_steps=372 deposits(bin)=112
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=6553 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=17 (OBS t=2008) I=100.0
t=3600 20% T=21 P=27 B=16 (OBS t=3520) I=100.0
t=5400 30% T=22 P=15 B=27 (OBS t=5504) I=100.0
t=7200 40% T=17 P=30 B=24 (OBS t=7002) I=100.0
t=9000 50% T=28 P=18 B=20 (OBS t=9001) I=100.0
t=10800 60% T=27 P=25 B=19 (OBS t=11007) I=100.0
t=12600 70% T=21 P=22 B=30 (OBS t=12507) I=100.0
t=14400 80% T=23 P=15 B=27 (OBS t=14502) I=100.0
t=16200 90% T=17 P=17 B=24 (OBS t=16040) I=100.0
t=18000 100% T=19 P=13 B=21 (OBS t=18001) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=862 biofilter first <= 25% (controller critical= readout)
t=1161 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1291 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 449t in 5 spans
t=1291-2544 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 403t in 4 spans
t=2544-3953 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 456t in 5 spans
t=3953-5177 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 481t in 5 spans
t=5177-6585 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 590t in 5 spans
t=6585-7838 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 435t in 5 spans
t=7838-8719 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 5 spans
t=8719-9893 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 282t in 5 spans
t=9893-11353 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 335t in 5 spans
t=11353-12705 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 499t in 5 spans
t=12705-13856 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 371t in 5 spans
t=13856-14674 A0.C12 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 262t in 3 spans
t=14674-15928 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 301t in 3 spans
t=15928-16969 A0.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 316t in 4 spans
t=16969-18000 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x2 | deposit x2 | idle 117t in 1 spans
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={2: 1, 4: 14} zone_lanes={'T': 24, 'P': 26, 'B/T': 8} mean_cycle=1199t idle=5561t (30.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 58, 'noop': 15, 'process': 56, 'deposit': 56}
t=41-1332 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 455t in 5 spans
t=1332-2600 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 452t in 5 spans
t=2600-3997 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 391t in 5 spans
t=3997-5197 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 417t in 5 spans
t=5197-6610 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 563t in 5 spans
t=6610-7902 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 498t in 5 spans
t=7902-9300 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 413t in 4 spans
t=9300-10474 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 341t in 5 spans
t=10474-11787 A1.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 330t in 5 spans
t=11787-13066 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 419t in 5 spans
t=13066-14118 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 373t in 5 spans
t=14118-15286 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 292t in 3 spans
t=15286-16431 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 302t in 5 spans
t=16431-17541 A1.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 295t in 4 spans
t=17541-18000 A1.C15 Z0>Z3 150t | gather x3 Z3(P)x3
t=0-18000 A1 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 20, 'P': 27, 'B/T': 12} mean_cycle=1197t idle=5541t (30.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 59, 'noop': 14, 'process': 56, 'deposit': 56}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17471-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17471 A1 process critical=power(13%) energy=100
t=17514 A1 deposit critical=power(12%) energy=100
t=17689 A0 noop critical=power(11%) energy=94
t=17707 A0 process critical=power(11%) energy=97
t=17753 A1 gather critical=power(11%) energy=100
t=17791 A0 deposit critical=power(11%) energy=100
t=17811 A1 gather critical=power(13%) energy=100
t=17854 A0 process critical=power(13%) energy=100
t=17913 A1 gather critical=power(13%) energy=99
t=17936 A0 deposit critical=power(13%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=34 {'noop': 4, 'process': 12, 'deposit': 10, 'gather': 8} bin_action_starts=24 | per-agent A0:17 A1:17
t=3600-5400 log_steps=37 {'deposit': 14, 'process': 12, 'gather': 9, 'noop': 2} bin_action_starts=27 | per-agent A0:19 A1:18
t=5400-7200 log_steps=33 {'gather': 15, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=29 | per-agent A0:16 A1:17
t=7200-9000 log_steps=41 {'noop': 4, 'process': 14, 'deposit': 14, 'gather': 9} bin_action_starts=28 | per-agent A0:23 A1:18
t=9000-10800 log_steps=34 {'gather': 12, 'process': 10, 'deposit': 10, 'noop': 2} bin_action_starts=28 | per-agent A0:16 A1:18
t=10800-12600 log_steps=39 {'gather': 11, 'noop': 4, 'process': 13, 'deposit': 11} bin_action_starts=29 | per-agent A0:21 A1:18
t=12600-14400 log_steps=39 {'deposit': 13, 'process': 11, 'gather': 12, 'noop': 3} bin_action_starts=30 | per-agent A0:17 A1:22
t=14400-16200 log_steps=38 {'process': 12, 'gather': 12, 'deposit': 11, 'noop': 3} bin_action_starts=30 | per-agent A0:19 A1:19
t=16200-18000 log_steps=41 {'gather': 13, 'deposit': 13, 'process': 12, 'noop': 3} bin_action_starts=31 | per-agent A0:20 A1:21
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 6000:1 8000:1 9000:1 11000:1 12000:1 13000:1 15000:1 16000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 3/117

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=21 A1 move_to critical=thermal(20%) energy=100
t=182 A0 gather critical=thermal(19%) energy=100
t=213 A1 gather critical=thermal(19%) energy=100
t=268 A0 gather critical=thermal(19%) energy=99
t=314 A1 gather critical=thermal(19%) energy=99
t=347 A0 gather critical=thermal(19%) energy=98
t=374 A1 gather critical=thermal(19%) energy=98
t=414 A0 gather critical=thermal(18%) energy=97
t=445 A1 gather critical=thermal(18%) energy=97
t=702 A0 noop critical=thermal(17%) energy=97
t=737 A1 noop critical=thermal(17%) energy=96
t=760 A0 process critical=thermal(17%) energy=100
t=782 A1 process critical=thermal(17%) energy=100
t=816 A0 deposit critical=thermal(17%) energy=100
t=862 A1 deposit critical=biofilter(19%) energy=100
t=893 A0 process critical=biofilter(18%) energy=100
t=953 A1 process critical=biofilter(18%) energy=100
t=975 A0 deposit critical=biofilter(18%) energy=100
t=1021 A0 process critical=biofilter(18%) energy=100
t=1029 A1 deposit critical=biofilter(18%) energy=100
t=1031 A1 process critical=biofilter(18%) energy=100
t=1062 A0 deposit critical=biofilter(18%) energy=100
t=1099 A1 deposit critical=biofilter(18%) energy=100
t=1161 A0 process critical=power(18%) energy=100
t=1188 A1 process critical=power(18%) energy=100
t=1225 A0 deposit critical=power(17%) energy=100
t=1238 A1 deposit critical=power(17%) energy=100
t=1484 A0 gather critical=power(16%) energy=100
t=1516 A1 gather critical=power(16%) energy=100
t=1545 A0 gather critical=power(15%) energy=100
t=1587 A1 gather critical=power(15%) energy=100
t=1603 A0 gather critical=power(15%) energy=99
t=1651 A1 gather critical=power(15%) energy=99
t=1674 A0 gather critical=power(15%) energy=99
t=1711 A1 gather critical=power(14%) energy=99
t=1985 A0 noop critical=power(13%) energy=95
t=2008 A1 noop critical=power(13%) energy=96
t=2026 A0 process critical=power(13%) energy=100
t=2050 A1 process critical=power(12%) energy=100
t=2099 A0 deposit critical=power(12%) energy=100
t=2158 A1 deposit critical=power(15%) energy=100
t=2182 A0 process critical=biofilter(16%) energy=100
t=2197 A1 process critical=biofilter(16%) energy=100
t=2238 A0 deposit critical=biofilter(16%) energy=100
t=2277 A1 deposit critical=biofilter(16%) energy=100
t=2316 A0 process critical=biofilter(16%) energy=100
t=2352 A1 process critical=biofilter(16%) energy=100
t=2406 A0 deposit critical=biofilter(16%) energy=100
t=2439 A1 deposit critical=biofilter(16%) energy=100
t=2478 A0 process critical=biofilter(16%) energy=100
t=2506 A1 process critical=biofilter(16%) energy=100
t=2523 A0 deposit critical=biofilter(16%) energy=100
t=2557 A1 deposit critical=biofilter(16%) energy=100
t=2797 A0 gather critical=biofilter(15%) energy=100
t=2826 A0 gather critical=biofilter(15%) energy=99
t=2861 A1 gather critical=biofilter(15%) energy=100
t=2868 A0 gather critical=biofilter(15%) energy=99
t=2906 A1 gather critical=biofilter(15%) energy=99
t=2934 A0 gather critical=biofilter(15%) energy=98
t=2967 A1 gather critical=biofilter(15%) energy=99
t=3043 A1 gather critical=biofilter(15%) energy=98
t=3357 A0 noop critical=biofilter(14%) energy=90
t=3422 A0 process critical=biofilter(14%) energy=100
t=3466 A1 noop critical=biofilter(14%) energy=95
t=3486 A0 deposit critical=biofilter(14%) energy=100
t=3520 A1 process critical=biofilter(16%) energy=100
t=3562 A0 process critical=biofilter(16%) energy=100
t=3579 A1 deposit critical=biofilter(16%) energy=100
t=3585 A1 process critical=biofilter(18%) energy=100
t=3624 A0 deposit critical=biofilter(18%) energy=100
t=3648 A1 deposit critical=biofilter(20%) energy=100
t=3677 A0 process critical=thermal(20%) energy=100
t=3711 A1 process critical=thermal(20%) energy=100
t=3738 A0 deposit critical=thermal(20%) energy=100
t=3783 A0 process critical=thermal(20%) energy=100
t=3820 A1 deposit critical=thermal(20%) energy=100
t=3856 A0 deposit critical=thermal(20%) energy=100
t=3902 A1 process critical=thermal(19%) energy=100
t=3945 A1 deposit critical=thermal(19%) energy=100
t=4121 A0 gather critical=thermal(19%) energy=100
t=4164 A1 gather critical=thermal(18%) energy=100
t=4183 A0 gather critical=thermal(18%) energy=99
t=4193 A1 gather critical=thermal(18%) energy=99
t=4218 A0 gather critical=thermal(18%) energy=98
t=4266 A1 gather critical=thermal(18%) energy=98
t=4307 A0 gather critical=thermal(18%) energy=97
t=4315 A1 gather critical=thermal(18%) energy=97
t=4556 A0 noop critical=thermal(17%) energy=90
t=4591 A0 process critical=thermal(17%) energy=95
t=4640 A1 noop critical=thermal(17%) energy=97
t=4668 A0 deposit critical=thermal(16%) energy=100
t=4678 A1 process critical=thermal(18%) energy=100
t=4713 A0 process critical=thermal(18%) energy=100
t=4761 A1 deposit critical=thermal(18%) energy=100
t=4789 A0 deposit critical=thermal(19%) energy=100
t=4817 A1 process critical=power(19%) energy=100
t=4852 A0 process critical=power(19%) energy=100
t=4882 A1 deposit critical=power(19%) energy=100
t=4908 A0 deposit critical=power(19%) energy=100
t=4934 A1 process critical=power(19%) energy=100
t=4990 A0 process critical=power(18%) energy=100
t=5015 A1 deposit critical=power(18%) energy=100
t=5050 A1 process critical=power(18%) energy=100
t=5101 A0 deposit critical=power(18%) energy=100
t=5151 A1 deposit critical=power(17%) energy=100
t=5349 A0 gather critical=power(16%) energy=100
t=5402 A1 gather critical=power(16%) energy=100
t=5419 A0 gather critical=power(16%) energy=100
t=5472 A1 gather critical=power(15%) energy=100
t=5504 A0 gather critical=power(15%) energy=99
t=5505 A1 gather critical=power(15%) energy=99
t=5540 A0 gather critical=power(15%) energy=99
t=5574 A1 gather critical=power(15%) energy=99
t=5855 A0 noop critical=power(13%) energy=90
t=5907 A1 noop critical=power(13%) energy=95
t=5939 A0 process critical=power(12%) energy=100
t=5963 A1 process critical=power(12%) energy=100
t=6006 A0 deposit critical=power(12%) energy=100
t=6034 A1 deposit critical=power(15%) energy=100
t=6071 A0 process critical=power(18%) energy=100
t=6119 A1 process critical=power(17%) energy=100
t=6154 A0 deposit critical=power(17%) energy=100
t=6192 A1 deposit critical=thermal(20%) energy=100
t=6228 A0 process critical=thermal(20%) energy=100
t=6262 A1 process critical=thermal(20%) energy=100
t=6308 A0 deposit critical=thermal(19%) energy=100
t=6360 A1 deposit critical=thermal(19%) energy=100
t=6397 A0 process critical=thermal(19%) energy=100
t=6402 A1 process critical=thermal(19%) energy=100
t=6456 A0 deposit critical=thermal(19%) energy=100
t=6512 A1 deposit critical=thermal(19%) energy=100
t=6737 A0 gather critical=thermal(18%) energy=100
t=6779 A1 gather critical=thermal(18%) energy=100
t=6812 A0 gather critical=thermal(17%) energy=99
t=6878 A1 gather critical=thermal(17%) energy=99
t=6929 A0 gather critical=thermal(17%) energy=98
t=6937 A1 gather critical=thermal(17%) energy=98
t=6984 A0 gather critical=thermal(17%) energy=97
t=7002 A1 gather critical=thermal(17%) energy=97
t=7263 A0 noop critical=thermal(16%) energy=97
t=7264 A1 noop critical=thermal(16%) energy=92
t=7316 A0 process critical=thermal(16%) energy=100
t=7351 A1 process critical=thermal(15%) energy=100
t=7388 A0 deposit critical=thermal(15%) energy=100
t=7436 A1 deposit critical=thermal(17%) energy=100
t=7472 A0 process critical=thermal(18%) energy=100
t=7514 A1 process critical=thermal(18%) energy=100
t=7532 A0 deposit critical=thermal(18%) energy=100
t=7572 A0 process critical=thermal(19%) energy=100
t=7600 A1 deposit critical=thermal(19%) energy=100
t=7641 A1 process critical=thermal(19%) energy=100
t=7671 A0 deposit critical=thermal(19%) energy=100
t=7711 A1 deposit critical=thermal(20%) energy=100
t=7736 A0 process critical=thermal(21%) energy=100
t=7749 A1 process critical=thermal(21%) energy=100
t=7770 A0 deposit critical=thermal(21%) energy=100
t=7847 A1 deposit critical=thermal(22%) energy=100
t=7979 A0 gather critical=thermal(22%) energy=100
t=8002 A0 gather critical=thermal(22%) energy=99
t=8025 A0 gather critical=thermal(22%) energy=98
t=8077 A0 gather critical=thermal(22%) energy=97
t=8164 A1 gather critical=thermal(21%) energy=100
t=8209 A1 gather critical=thermal(21%) energy=99
t=8236 A1 gather critical=thermal(21%) energy=99
t=8289 A1 gather critical=thermal(21%) energy=98
t=8315 A0 noop critical=thermal(21%) energy=94
t=8370 A0 process critical=thermal(21%) energy=100
t=8416 A0 deposit critical=thermal(20%) energy=100
t=8435 A0 process critical=power(21%) energy=100
t=8505 A0 deposit critical=power(21%) energy=100
t=8513 A0 process critical=power(21%) energy=100
t=8554 A0 deposit critical=power(20%) energy=100
t=8612 A0 process critical=power(20%) energy=100
t=8657 A0 deposit critical=power(20%) energy=100
t=8723 A1 noop critical=power(19%) energy=93
t=8747 A1 process critical=power(19%) energy=97
t=8801 A1 deposit critical=power(19%) energy=100
t=8860 A1 process critical=power(19%) energy=100
t=8924 A0 gather critical=power(18%) energy=100
t=8957 A1 deposit critical=power(18%) energy=100
t=9001 A0 gather critical=power(18%) energy=100
t=9023 A1 process critical=power(18%) energy=100
t=9072 A0 gather critical=power(17%) energy=99
t=9099 A1 deposit critical=power(17%) energy=100
t=9137 A0 gather critical=power(17%) energy=99
t=9159 A1 process critical=power(17%) energy=100
t=9237 A1 deposit critical=power(16%) energy=100
t=9471 A0 noop critical=power(15%) energy=96
t=9492 A1 gather critical=power(15%) energy=100
t=9539 A0 process critical=power(14%) energy=100
t=9564 A1 gather critical=power(14%) energy=100
t=9599 A0 deposit critical=power(14%) energy=100
t=9605 A1 gather critical=power(17%) energy=99
t=9658 A0 process critical=power(17%) energy=100
t=9659 A1 gather critical=power(17%) energy=99
t=9705 A0 deposit critical=power(16%) energy=100
t=9741 A0 process critical=power(19%) energy=100
t=9782 A0 deposit critical=power(19%) energy=100
t=9802 A0 process critical=biofilter(19%) energy=100
t=9841 A0 deposit critical=biofilter(19%) energy=100
t=9993 A1 noop critical=biofilter(19%) energy=98
t=10031 A1 process critical=biofilter(19%) energy=100
t=10065 A1 deposit critical=biofilter(19%) energy=100
t=10100 A1 process critical=biofilter(19%) energy=100
t=10132 A1 deposit critical=biofilter(19%) energy=100
t=10185 A1 process critical=biofilter(18%) energy=100
t=10232 A0 gather critical=biofilter(18%) energy=100
t=10263 A1 deposit critical=biofilter(18%) energy=100
t=10303 A0 gather critical=biofilter(18%) energy=99
t=10320 A1 process critical=biofilter(18%) energy=100
t=10352 A0 gather critical=biofilter(18%) energy=99
t=10390 A1 deposit critical=biofilter(18%) energy=100
t=10422 A0 gather critical=biofilter(18%) energy=98
t=10747 A1 gather critical=biofilter(17%) energy=100
t=10807 A1 gather critical=biofilter(17%) energy=99
t=10848 A1 gather critical=biofilter(17%) energy=99
t=10878 A0 noop critical=biofilter(17%) energy=94
t=10893 A1 gather critical=biofilter(17%) energy=98
t=10904 A0 process critical=biofilter(17%) energy=98
t=10980 A0 deposit critical=biofilter(17%) energy=100
t=11007 A0 process critical=biofilter(19%) energy=100
t=11063 A0 deposit critical=biofilter(19%) energy=100
t=11133 A0 process critical=biofilter(21%) energy=100
t=11193 A0 deposit critical=biofilter(21%) energy=100
t=11207 A0 process critical=biofilter(23%) energy=100
t=11281 A0 deposit critical=biofilter(23%) energy=100
t=11317 A1 noop critical=power(23%) energy=92
t=11356 A1 process critical=power(23%) energy=97
t=11403 A1 deposit critical=power(23%) energy=100
t=11432 A1 process critical=power(23%) energy=100
t=11463 A1 deposit critical=power(23%) energy=100
t=11555 A1 process critical=power(22%) energy=100
t=11595 A0 gather critical=power(22%) energy=100
t=11613 A1 deposit critical=power(22%) energy=100
t=11654 A0 gather critical=power(21%) energy=100
t=11669 A1 process critical=power(21%) energy=100
t=11691 A0 gather critical=power(21%) energy=99
t=11717 A1 deposit critical=power(21%) energy=100
t=11730 A0 gather critical=power(21%) energy=99
t=11959 A1 gather critical=power(19%) energy=100
t=12012 A1 gather critical=power(19%) energy=100
t=12066 A0 noop critical=power(19%) energy=96
t=12091 A1 gather critical=power(19%) energy=99
t=12138 A0 process critical=power(18%) energy=100
t=12153 A1 gather critical=power(18%) energy=99
t=12199 A0 deposit critical=power(18%) energy=100
t=12317 A0 process critical=power(20%) energy=100
t=12351 A0 deposit critical=power(20%) energy=100
t=12404 A0 process critical=thermal(21%) energy=100
t=12453 A0 deposit critical=thermal(21%) energy=100
t=12507 A1 noop critical=thermal(21%) energy=95
t=12531 A0 process critical=thermal(21%) energy=100
t=12567 A1 process critical=thermal(21%) energy=100
t=12606 A0 deposit critical=thermal(21%) energy=100
t=12670 A1 deposit critical=thermal(20%) energy=100
t=12703 A1 process critical=thermal(20%) energy=100
t=12749 A1 deposit critical=thermal(20%) energy=100
t=12797 A1 process critical=thermal(20%) energy=100
t=12837 A1 deposit critical=thermal(20%) energy=100
t=12862 A1 process critical=thermal(20%) energy=100
t=12898 A0 gather critical=thermal(20%) energy=100
t=12967 A1 deposit critical=thermal(19%) energy=100
t=12996 A0 gather critical=thermal(19%) energy=99
t=13101 A0 gather critical=thermal(19%) energy=98
t=13120 A0 gather critical=thermal(19%) energy=97
t=13223 A1 gather critical=thermal(18%) energy=100
t=13260 A1 gather critical=thermal(18%) energy=99
t=13283 A1 gather critical=thermal(18%) energy=98
t=13314 A1 gather critical=thermal(18%) energy=97
t=13345 A0 noop critical=thermal(18%) energy=91
t=13444 A0 process critical=thermal(18%) energy=100
t=13481 A0 deposit critical=thermal(17%) energy=100
t=13534 A0 process critical=thermal(19%) energy=100
t=13573 A0 deposit critical=thermal(19%) energy=100
t=13605 A1 noop critical=thermal(20%) energy=91
t=13650 A0 process critical=thermal(20%) energy=100
t=13656 A1 process critical=thermal(20%) energy=98
t=13685 A0 deposit critical=thermal(20%) energy=100
t=13723 A0 process critical=power(20%) energy=100
t=13754 A1 deposit critical=power(19%) energy=100
t=13784 A0 deposit critical=power(19%) energy=100
t=13818 A1 process critical=power(19%) energy=100
t=13887 A1 deposit critical=power(19%) energy=100
t=13910 A1 process critical=power(18%) energy=100
t=13956 A1 deposit critical=power(18%) energy=100
t=13973 A1 process critical=power(18%) energy=100
t=14047 A0 gather critical=power(18%) energy=100
t=14091 A1 deposit critical=power(17%) energy=100
t=14092 A0 gather critical=power(17%) energy=100
t=14311 A1 gather critical=power(16%) energy=100
t=14332 A0 noop critical=power(16%) energy=91
t=14367 A1 gather critical=power(16%) energy=100
t=14408 A0 process critical=power(15%) energy=100
t=14445 A1 gather critical=power(15%) energy=99
t=14502 A0 deposit critical=power(15%) energy=100
t=14518 A1 gather critical=power(18%) energy=99
t=14539 A0 process critical=power(18%) energy=100
t=14624 A0 deposit critical=power(17%) energy=100
t=14813 A1 noop critical=power(17%) energy=92
t=14830 A1 process critical=power(17%) energy=94
t=14877 A0 gather critical=power(17%) energy=100
t=14884 A1 deposit critical=power(16%) energy=100
t=14920 A1 process critical=power(17%) energy=100
t=14992 A0 gather critical=power(17%) energy=100
t=15026 A1 deposit critical=power(17%) energy=100
t=15053 A0 gather critical=power(17%) energy=99
t=15090 A1 process critical=power(17%) energy=100
t=15126 A0 gather critical=power(17%) energy=99
t=15154 A1 deposit critical=power(17%) energy=100
t=15212 A1 process critical=power(17%) energy=100
t=15247 A1 deposit critical=power(17%) energy=100
t=15448 A0 noop critical=power(17%) energy=97
t=15463 A0 process critical=power(17%) energy=99
t=15484 A1 gather critical=power(17%) energy=100
t=15517 A0 deposit critical=power(17%) energy=100
t=15563 A1 gather critical=power(17%) energy=100
t=15592 A0 process critical=power(17%) energy=100
t=15610 A1 gather critical=power(17%) energy=99
t=15655 A0 deposit critical=power(17%) energy=100
t=15697 A1 gather critical=power(17%) energy=99
t=15720 A0 process critical=power(17%) energy=100
t=15786 A0 deposit critical=power(17%) energy=100
t=15854 A0 process critical=power(18%) energy=100
t=15892 A0 deposit critical=power(17%) energy=100
t=15989 A1 noop critical=thermal(17%) energy=92
t=16040 A1 process critical=thermal(17%) energy=99
t=16092 A0 gather critical=thermal(17%) energy=100
t=16133 A1 deposit critical=thermal(17%) energy=100
t=16158 A0 gather critical=thermal(16%) energy=99
t=16188 A1 process critical=thermal(16%) energy=100
t=16208 A0 gather critical=thermal(16%) energy=98
t=16239 A1 deposit critical=thermal(16%) energy=100
t=16245 A0 gather critical=thermal(16%) energy=97
t=16246 A1 process critical=thermal(16%) energy=100
t=16306 A1 deposit critical=thermal(16%) energy=100
t=16321 A1 process critical=thermal(16%) energy=100
t=16385 A1 deposit critical=thermal(16%) energy=100
t=16497 A0 noop critical=thermal(15%) energy=93
t=16513 A0 process critical=thermal(15%) energy=96
t=16571 A0 deposit critical=thermal(15%) energy=100
t=16619 A0 process critical=thermal(17%) energy=100
t=16637 A1 gather critical=thermal(17%) energy=100
t=16670 A0 deposit critical=thermal(16%) energy=100
t=16685 A1 gather critical=power(17%) energy=99
t=16715 A0 process critical=power(17%) energy=100
t=16764 A1 gather critical=power(17%) energy=98
t=16790 A0 deposit critical=power(17%) energy=100
t=16809 A1 gather critical=power(17%) energy=97
t=16849 A0 process critical=power(16%) energy=100
t=16898 A0 deposit critical=power(16%) energy=100
t=17086 A1 noop critical=power(15%) energy=94
t=17145 A1 process critical=power(15%) energy=100
t=17168 A0 gather critical=power(14%) energy=100
t=17198 A1 deposit critical=power(14%) energy=100
t=17218 A0 gather critical=power(14%) energy=100
t=17232 A1 process critical=power(14%) energy=100
t=17248 A0 gather critical=power(14%) energy=99
t=17274 A1 deposit critical=power(14%) energy=100
t=17325 A0 gather critical=power(13%) energy=99
t=17376 A1 process critical=power(13%) energy=100
t=17459 A1 deposit critical=power(13%) energy=100
t=17471 A1 process critical=power(13%) energy=100
t=17514 A1 deposit critical=power(12%) energy=100
t=17689 A0 noop critical=power(11%) energy=94
t=17707 A0 process critical=power(11%) energy=97
t=17753 A1 gather critical=power(11%) energy=100
t=17791 A0 deposit critical=power(11%) energy=100
t=17811 A1 gather critical=power(13%) energy=100
t=17854 A0 process critical=power(13%) energy=100
t=17913 A1 gather critical=power(13%) energy=99
t=17936 A0 deposit critical=power(13%) energy=100
