## H. HEADER
t=0-16010 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k32/s7_a1 controller=heuristic condition=heuristic_L1_k32 config=level1_1x arm=k32 K=32 jitter_cv=0.5 seed=7
t=0-16010 outcome=loss survival=16010/18000 realized_gap=42.69 cv=0.91 dispatches=374 log_steps=324 deposits(bin)=96
t=0-16010 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-16010 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-16010 digest_version=1.1 est_tokens=5812 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=9 B=17 (OBS t=2007) I=100.0
t=3600 20% T=21 P=21 B=18 (OBS t=3535) I=100.0
t=5400 30% T=13 P=29 B=26 (OBS t=5515) I=100.0
t=7200 40% T=17 P=17 B=24 (OBS t=7011) I=100.0
t=9000 50% T=17 P=18 B=20 (OBS t=9026) I=100.0
t=10800 60% T=19 P=6 B=17 (OBS t=11029) I=100.0
t=12600 70% T=13 P=9 B=14 (OBS t=12537) I=100.0
t=14400 80% T=6 P=4 B=11 (OBS t=14516) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=826 power first <= 25% (controller critical= readout)
t=1931 power first <= 10% (controller critical= readout)
t=2094 biofilter first <= 25% (controller critical= readout)
t=14951 power first <= 0% (controller critical= readout)
t=15010 integrity first < 100 (99.90)
t=16010 integrity floor 0.00
t=16010 DEATH killing lane (last critical readout): power (0% at t=15924)

## T. TRIP/CYCLE TABLE
t=21-1239 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 431t in 5 spans
t=1239-2369 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 276t in 4 spans
t=2369-3830 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 402t in 5 spans
t=3830-5138 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 496t in 5 spans
t=5138-6416 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 516t in 5 spans
t=6416-7774 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 533t in 5 spans
t=7774-8999 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 389t in 5 spans
t=8999-10280 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 530t in 5 spans
t=10280-11416 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 416t in 5 spans
t=11416-12664 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 462t in 5 spans
t=12664-14073 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 575t in 4 spans
t=14073-15348 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 385t in 5 spans
t=15348-16010 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x1
t=0-16010 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 20, 'P': 28, 'B/T': 4} mean_cycle=1230t idle=5411t (33.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 52, 'noop': 13, 'process': 49, 'deposit': 48}
t=49-1310 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 440t in 5 spans
t=1310-2454 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 324t in 4 spans
t=2454-3922 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 473t in 5 spans
t=3922-5170 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 416t in 5 spans
t=5170-6483 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 518t in 5 spans
t=6483-7806 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 526t in 5 spans
t=7806-9069 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 426t in 5 spans
t=9069-10329 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 536t in 5 spans
t=10329-11544 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 375t in 5 spans
t=11544-12681 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 417t in 5 spans
t=12681-14108 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 580t in 5 spans
t=14108-15466 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 404t in 5 spans
t=15466-16010 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-16010 A1 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 20, 'P': 28, 'B/T': 4} mean_cycle=1228t idle=5464t (34.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 52, 'noop': 12, 'process': 48, 'deposit': 48}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=14951 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 process, A1 Z0 noop
t=15010-16010 E.3 integrity 100.0->0.0 (declining, until end)
t=16010 E.4 end of metrics log outcome=loss
t=15120-16010 TERMINAL SEGMENT (last 15 logged steps):
t=15120 A0 process critical=power(0%) energy=100
t=15207 A1 deposit critical=power(0%) energy=100
t=15243 A0 deposit critical=power(0%) energy=100
t=15285 A1 process critical=power(0%) energy=100
t=15435 A1 deposit critical=power(0%) energy=100
t=15531 A0 gather critical=power(0%) energy=100
t=15563 A0 gather critical=power(0%) energy=100
t=15603 A0 gather critical=power(0%) energy=99
t=15622 A0 gather critical=power(0%) energy=99
t=15654 A1 gather critical=power(0%) energy=100
t=15710 A1 gather critical=power(0%) energy=100
t=15741 A1 gather critical=power(0%) energy=99
t=15761 A1 gather critical=power(0%) energy=99
t=15923 A0 noop critical=power(0%) energy=92
t=15924 A0 process critical=power(0%) energy=92

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=36 {'noop': 4, 'process': 13, 'deposit': 11, 'gather': 8} bin_action_starts=25 | per-agent A0:19 A1:17
t=3600-5400 log_steps=36 {'deposit': 13, 'process': 11, 'gather': 10, 'noop': 2} bin_action_starts=27 | per-agent A0:17 A1:19
t=5400-7200 log_steps=35 {'gather': 14, 'noop': 4, 'process': 9, 'deposit': 8} bin_action_starts=29 | per-agent A0:18 A1:17
t=7200-9000 log_steps=40 {'process': 15, 'deposit': 15, 'gather': 8, 'noop': 2} bin_action_starts=28 | per-agent A0:20 A1:20
t=9000-10800 log_steps=35 {'deposit': 9, 'gather': 16, 'noop': 2, 'process': 8} bin_action_starts=31 | per-agent A0:17 A1:18
t=10800-12600 log_steps=43 {'noop': 4, 'process': 16, 'deposit': 15, 'gather': 8} bin_action_starts=28 | per-agent A0:22 A1:21
t=12600-14400 log_steps=32 {'deposit': 9, 'gather': 13, 'noop': 2, 'process': 8} bin_action_starts=27 | per-agent A0:16 A1:16
t=14400-16200 log_steps=31 {'gather': 11, 'noop': 3, 'process': 9, 'deposit': 8} bin_action_starts=26 | per-agent A0:16 A1:15
t=0-16010 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 4000:1 7000:1 8000:1 9000:1
t=0-16010 gathers in a zone not serving the critical lane at dispatch: 8/104

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=29 A1 move_to critical=thermal(20%) energy=100
t=170 A0 gather critical=thermal(19%) energy=100
t=220 A1 gather critical=thermal(19%) energy=100
t=259 A0 gather critical=thermal(19%) energy=99
t=308 A1 gather critical=thermal(19%) energy=99
t=344 A0 gather critical=thermal(19%) energy=98
t=382 A1 gather critical=thermal(19%) energy=98
t=417 A0 gather critical=thermal(18%) energy=97
t=422 A1 gather critical=thermal(18%) energy=97
t=668 A0 noop critical=thermal(17%) energy=91
t=708 A0 process critical=thermal(17%) energy=97
t=730 A1 noop critical=thermal(17%) energy=94
t=767 A1 process critical=thermal(17%) energy=100
t=805 A0 deposit critical=thermal(17%) energy=100
t=826 A1 deposit critical=power(18%) energy=100
t=885 A0 process critical=power(18%) energy=100
t=926 A1 process critical=power(18%) energy=100
t=977 A0 deposit critical=power(17%) energy=100
t=999 A1 deposit critical=power(17%) energy=100
t=1019 A0 process critical=power(17%) energy=100
t=1045 A1 process critical=power(17%) energy=100
t=1075 A0 deposit critical=power(16%) energy=100
t=1117 A1 deposit critical=power(16%) energy=100
t=1153 A0 process critical=power(16%) energy=100
t=1178 A1 process critical=power(16%) energy=100
t=1195 A0 deposit critical=power(15%) energy=100
t=1271 A1 deposit critical=power(15%) energy=100
t=1459 A0 gather critical=power(13%) energy=100
t=1487 A1 gather critical=power(13%) energy=100
t=1517 A0 gather critical=power(13%) energy=100
t=1536 A1 gather critical=power(13%) energy=100
t=1576 A0 gather critical=power(12%) energy=99
t=1607 A1 gather critical=power(12%) energy=99
t=1616 A0 gather critical=power(12%) energy=99
t=1661 A1 gather critical=power(12%) energy=99
t=1931 A0 noop critical=power(10%) energy=90
t=1953 A0 process critical=power(9%) energy=94
t=1978 A1 noop critical=power(9%) energy=90
t=1990 A1 process critical=power(9%) energy=92
t=2007 A0 deposit critical=power(9%) energy=100
t=2031 A0 process critical=power(12%) energy=100
t=2084 A1 deposit critical=power(11%) energy=100
t=2085 A0 deposit critical=power(14%) energy=100
t=2094 A1 process critical=biofilter(16%) energy=100
t=2130 A0 process critical=biofilter(16%) energy=100
t=2185 A1 deposit critical=biofilter(16%) energy=100
t=2226 A0 deposit critical=biofilter(16%) energy=100
t=2228 A1 process critical=biofilter(16%) energy=100
t=2229 A0 process critical=biofilter(16%) energy=100
t=2267 A1 deposit critical=biofilter(16%) energy=100
t=2287 A0 deposit critical=biofilter(16%) energy=100
t=2301 A1 process critical=biofilter(16%) energy=100
t=2399 A1 deposit critical=biofilter(16%) energy=100
t=2649 A0 gather critical=biofilter(15%) energy=100
t=2690 A0 gather critical=biofilter(15%) energy=99
t=2750 A1 gather critical=biofilter(15%) energy=100
t=2797 A0 gather critical=biofilter(15%) energy=99
t=2837 A1 gather critical=biofilter(15%) energy=99
t=2838 A0 gather critical=biofilter(15%) energy=98
t=2860 A1 gather critical=biofilter(15%) energy=99
t=2908 A1 gather critical=biofilter(15%) energy=98
t=3288 A0 noop critical=biofilter(14%) energy=95
t=3309 A1 noop critical=biofilter(14%) energy=94
t=3334 A0 process critical=biofilter(14%) energy=100
t=3383 A1 process critical=biofilter(14%) energy=100
t=3415 A0 deposit critical=biofilter(14%) energy=100
t=3433 A1 deposit critical=biofilter(16%) energy=100
t=3480 A0 process critical=biofilter(18%) energy=100
t=3535 A1 process critical=biofilter(18%) energy=100
t=3560 A0 deposit critical=biofilter(18%) energy=100
t=3570 A0 process critical=biofilter(20%) energy=100
t=3600 A1 deposit critical=biofilter(20%) energy=100
t=3630 A0 deposit critical=power(20%) energy=100
t=3657 A1 process critical=power(20%) energy=100
t=3711 A0 process critical=power(19%) energy=100
t=3727 A1 deposit critical=power(19%) energy=100
t=3779 A1 process critical=power(19%) energy=100
t=3791 A0 deposit critical=power(19%) energy=100
t=3852 A1 deposit critical=power(18%) energy=100
t=4020 A0 gather critical=power(17%) energy=100
t=4054 A0 gather critical=power(17%) energy=100
t=4095 A1 gather critical=power(16%) energy=100
t=4124 A0 gather critical=power(16%) energy=99
t=4160 A1 gather critical=power(16%) energy=100
t=4201 A0 gather critical=power(15%) energy=99
t=4233 A1 gather critical=power(15%) energy=99
t=4318 A1 gather critical=power(14%) energy=99
t=4502 A0 noop critical=power(13%) energy=90
t=4549 A0 process critical=power(13%) energy=97
t=4614 A1 noop critical=power(12%) energy=91
t=4675 A0 deposit critical=power(12%) energy=100
t=4676 A1 process critical=power(15%) energy=100
t=4690 A0 process critical=power(15%) energy=100
t=4726 A1 deposit critical=power(14%) energy=100
t=4764 A0 deposit critical=thermal(16%) energy=100
t=4800 A1 process critical=thermal(16%) energy=100
t=4825 A0 process critical=thermal(16%) energy=100
t=4867 A1 deposit critical=thermal(16%) energy=100
t=4904 A0 deposit critical=thermal(16%) energy=100
t=4928 A1 process critical=thermal(16%) energy=100
t=4999 A0 process critical=thermal(15%) energy=100
t=5037 A1 deposit critical=thermal(15%) energy=100
t=5060 A0 deposit critical=thermal(15%) energy=100
t=5090 A1 process critical=thermal(15%) energy=100
t=5149 A1 deposit critical=thermal(15%) energy=100
t=5313 A0 gather critical=thermal(14%) energy=100
t=5359 A1 gather critical=thermal(14%) energy=100
t=5415 A0 gather critical=thermal(14%) energy=99
t=5420 A1 gather critical=thermal(14%) energy=99
t=5446 A0 gather critical=thermal(14%) energy=98
t=5473 A1 gather critical=thermal(13%) energy=98
t=5515 A0 gather critical=thermal(13%) energy=97
t=5564 A1 gather critical=thermal(13%) energy=97
t=5760 A0 noop critical=thermal(12%) energy=90
t=5790 A0 process critical=thermal(12%) energy=95
t=5825 A1 noop critical=thermal(12%) energy=93
t=5870 A0 deposit critical=thermal(12%) energy=100
t=5904 A1 process critical=thermal(14%) energy=100
t=5935 A0 process critical=thermal(14%) energy=100
t=5992 A1 deposit critical=thermal(14%) energy=100
t=6041 A0 deposit critical=thermal(14%) energy=100
t=6068 A1 process critical=thermal(15%) energy=100
t=6144 A0 process critical=thermal(15%) energy=100
t=6158 A1 deposit critical=thermal(15%) energy=100
t=6205 A1 process critical=thermal(16%) energy=100
t=6233 A0 deposit critical=thermal(16%) energy=100
t=6267 A0 process critical=thermal(16%) energy=100
t=6310 A1 deposit critical=thermal(16%) energy=100
t=6346 A0 deposit critical=thermal(17%) energy=100
t=6388 A1 process critical=thermal(18%) energy=100
t=6446 A1 deposit critical=thermal(18%) energy=100
t=6583 A0 gather critical=thermal(18%) energy=100
t=6639 A1 gather critical=thermal(18%) energy=100
t=6656 A0 gather critical=thermal(18%) energy=99
t=6688 A1 gather critical=thermal(18%) energy=99
t=6702 A0 gather critical=thermal(18%) energy=98
t=6746 A1 gather critical=thermal(18%) energy=98
t=6803 A0 gather critical=thermal(17%) energy=97
t=6821 A1 gather critical=thermal(17%) energy=97
t=7101 A0 noop critical=power(16%) energy=94
t=7140 A1 noop critical=power(16%) energy=93
t=7196 A0 process critical=power(15%) energy=100
t=7212 A1 process critical=power(15%) energy=100
t=7262 A0 deposit critical=power(15%) energy=100
t=7318 A1 deposit critical=power(14%) energy=100
t=7373 A0 process critical=power(14%) energy=100
t=7402 A1 process critical=power(14%) energy=100
t=7422 A0 deposit critical=power(14%) energy=100
t=7470 A0 process critical=power(13%) energy=100
t=7504 A1 deposit critical=power(13%) energy=100
t=7538 A0 deposit critical=power(13%) energy=100
t=7593 A1 process critical=power(12%) energy=100
t=7621 A0 process critical=power(12%) energy=100
t=7648 A1 deposit critical=power(12%) energy=100
t=7650 A1 process critical=power(12%) energy=100
t=7695 A0 deposit critical=power(11%) energy=100
t=7732 A1 deposit critical=power(11%) energy=100
t=7948 A0 gather critical=power(9%) energy=100
t=7997 A1 gather critical=power(9%) energy=100
t=8053 A0 gather critical=power(9%) energy=100
t=8111 A1 gather critical=power(8%) energy=100
t=8132 A0 gather critical=power(8%) energy=99
t=8178 A1 gather critical=power(8%) energy=99
t=8180 A0 gather critical=power(8%) energy=99
t=8195 A1 gather critical=power(7%) energy=99
t=8470 A0 noop critical=power(5%) energy=97
t=8503 A1 noop critical=power(5%) energy=95
t=8543 A0 process critical=power(5%) energy=100
t=8591 A1 process critical=power(4%) energy=100
t=8620 A0 deposit critical=power(4%) energy=100
t=8632 A0 process critical=power(7%) energy=100
t=8655 A1 deposit critical=power(7%) energy=100
t=8704 A1 process critical=power(9%) energy=100
t=8710 A0 deposit critical=power(9%) energy=100
t=8732 A0 process critical=power(12%) energy=100
t=8780 A1 deposit critical=power(12%) energy=100
t=8825 A0 deposit critical=power(14%) energy=100
t=8857 A1 process critical=power(17%) energy=100
t=8902 A0 process critical=power(17%) energy=100
t=8937 A1 deposit critical=power(17%) energy=100
t=8950 A0 deposit critical=thermal(17%) energy=100
t=8957 A1 process critical=thermal(17%) energy=100
t=9026 A1 deposit critical=thermal(17%) energy=100
t=9175 A0 gather critical=thermal(17%) energy=100
t=9213 A1 gather critical=thermal(16%) energy=100
t=9235 A0 gather critical=thermal(16%) energy=99
t=9236 A1 gather critical=thermal(16%) energy=99
t=9280 A0 gather critical=thermal(16%) energy=98
t=9308 A1 gather critical=thermal(16%) energy=98
t=9309 A0 gather critical=thermal(16%) energy=97
t=9327 A1 gather critical=thermal(16%) energy=97
t=9610 A0 noop critical=power(14%) energy=98
t=9653 A1 noop critical=power(14%) energy=100
t=9692 A0 process critical=power(14%) energy=100
t=9693 A1 process critical=power(14%) energy=100
t=9739 A0 deposit critical=power(13%) energy=100
t=9792 A1 deposit critical=power(13%) energy=100
t=9819 A0 process critical=power(12%) energy=100
t=9843 A1 process critical=power(12%) energy=100
t=9906 A0 deposit critical=power(12%) energy=100
t=9910 A1 deposit critical=power(12%) energy=100
t=9950 A0 process critical=power(11%) energy=100
t=10021 A1 process critical=power(11%) energy=100
t=10038 A0 deposit critical=power(11%) energy=100
t=10081 A0 process critical=power(10%) energy=100
t=10143 A1 deposit critical=power(10%) energy=100
t=10173 A0 deposit critical=power(10%) energy=100
t=10214 A1 process critical=power(9%) energy=100
t=10278 A1 deposit critical=power(9%) energy=100
t=10451 A0 gather critical=power(7%) energy=100
t=10467 A0 gather critical=power(7%) energy=100
t=10493 A0 gather critical=power(7%) energy=99
t=10539 A1 gather critical=power(7%) energy=100
t=10573 A0 gather critical=power(6%) energy=99
t=10591 A1 gather critical=power(6%) energy=100
t=10685 A1 gather critical=power(6%) energy=99
t=10735 A1 gather critical=power(5%) energy=99
t=10860 A0 noop critical=power(4%) energy=94
t=10919 A0 process critical=power(4%) energy=100
t=10958 A0 deposit critical=power(3%) energy=100
t=10989 A0 process critical=power(6%) energy=100
t=11029 A1 noop critical=power(6%) energy=94
t=11030 A0 deposit critical=power(6%) energy=100
t=11079 A1 process critical=power(7%) energy=100
t=11116 A0 process critical=power(7%) energy=100
t=11137 A1 deposit critical=power(7%) energy=100
t=11190 A1 process critical=power(8%) energy=100
t=11251 A0 deposit critical=power(7%) energy=100
t=11261 A1 deposit critical=power(8%) energy=100
t=11282 A0 process critical=power(9%) energy=100
t=11319 A1 process critical=power(9%) energy=100
t=11354 A0 deposit critical=power(8%) energy=100
t=11380 A1 deposit critical=power(9%) energy=100
t=11462 A1 process critical=power(9%) energy=100
t=11511 A1 deposit critical=power(9%) energy=100
t=11593 A0 gather critical=power(9%) energy=100
t=11641 A0 gather critical=power(9%) energy=100
t=11702 A0 gather critical=power(8%) energy=99
t=11747 A1 gather critical=power(8%) energy=100
t=11765 A0 gather critical=power(8%) energy=99
t=11801 A1 gather critical=power(8%) energy=100
t=11822 A1 gather critical=power(7%) energy=99
t=11853 A1 gather critical=power(7%) energy=99
t=12062 A0 noop critical=power(6%) energy=95
t=12097 A0 process critical=power(5%) energy=100
t=12124 A1 noop critical=power(5%) energy=91
t=12169 A1 process critical=power(5%) energy=98
t=12202 A0 deposit critical=power(4%) energy=100
t=12221 A1 deposit critical=power(6%) energy=100
t=12243 A0 process critical=power(7%) energy=100
t=12275 A1 process critical=power(7%) energy=100
t=12305 A0 deposit critical=power(7%) energy=100
t=12340 A1 deposit critical=power(7%) energy=100
t=12372 A0 process critical=power(8%) energy=100
t=12407 A1 process critical=power(8%) energy=100
t=12437 A0 deposit critical=power(8%) energy=100
t=12449 A1 deposit critical=power(8%) energy=100
t=12488 A0 process critical=power(9%) energy=100
t=12537 A1 process critical=power(9%) energy=100
t=12576 A0 deposit critical=power(8%) energy=100
t=12605 A1 deposit critical=power(9%) energy=100
t=12845 A0 gather critical=power(8%) energy=100
t=12871 A1 gather critical=power(8%) energy=100
t=12881 A0 gather critical=power(8%) energy=100
t=12901 A1 gather critical=power(8%) energy=100
t=12941 A0 gather critical=power(8%) energy=99
t=12981 A1 gather critical=power(7%) energy=99
t=13016 A0 gather critical=power(7%) energy=99
t=13072 A1 gather critical=power(6%) energy=99
t=13343 A0 noop critical=power(4%) energy=91
t=13358 A0 process critical=power(4%) energy=93
t=13388 A1 noop critical=power(4%) energy=92
t=13432 A0 deposit critical=power(4%) energy=100
t=13459 A1 process critical=power(5%) energy=100
t=13508 A0 process critical=power(5%) energy=100
t=13550 A1 deposit critical=power(5%) energy=100
t=13597 A0 deposit critical=power(5%) energy=100
t=13626 A1 process critical=power(6%) energy=100
t=13699 A0 process critical=power(5%) energy=100
t=13751 A1 deposit critical=power(5%) energy=100
t=13780 A0 deposit critical=power(6%) energy=100
t=13813 A1 process critical=power(7%) energy=100
t=13887 A0 process critical=power(6%) energy=100
t=13914 A1 deposit critical=power(6%) energy=100
t=13960 A1 process critical=power(6%) energy=100
t=14008 A0 deposit critical=power(6%) energy=100
t=14040 A1 deposit critical=power(7%) energy=100
t=14221 A0 gather critical=power(6%) energy=100
t=14253 A1 gather critical=power(6%) energy=100
t=14299 A0 gather critical=power(6%) energy=99
t=14340 A1 gather critical=power(5%) energy=99
t=14375 A0 gather critical=power(5%) energy=98
t=14408 A1 gather critical=power(5%) energy=98
t=14436 A0 gather critical=power(5%) energy=97
t=14479 A1 gather critical=power(4%) energy=97
t=14717 A0 noop critical=power(2%) energy=94
t=14745 A1 noop critical=power(2%) energy=95
t=14754 A0 process critical=power(2%) energy=100
t=14815 A1 process critical=power(2%) energy=100
t=14855 A0 deposit critical=power(1%) energy=100
t=14904 A1 deposit critical=power(1%) energy=100
t=14922 A0 process critical=power(1%) energy=100
t=14951 A1 process critical=power(0%) energy=100
t=14954 A0 deposit critical=power(0%) energy=100
t=14998 A0 process critical=power(0%) energy=100
t=15045 A1 deposit critical=power(0%) energy=100
t=15047 A0 deposit critical=power(0%) energy=100
t=15078 A1 process critical=power(0%) energy=100
t=15120 A0 process critical=power(0%) energy=100
t=15207 A1 deposit critical=power(0%) energy=100
t=15243 A0 deposit critical=power(0%) energy=100
t=15285 A1 process critical=power(0%) energy=100
t=15435 A1 deposit critical=power(0%) energy=100
t=15531 A0 gather critical=power(0%) energy=100
t=15563 A0 gather critical=power(0%) energy=100
t=15603 A0 gather critical=power(0%) energy=99
t=15622 A0 gather critical=power(0%) energy=99
t=15654 A1 gather critical=power(0%) energy=100
t=15710 A1 gather critical=power(0%) energy=100
t=15741 A1 gather critical=power(0%) energy=99
t=15761 A1 gather critical=power(0%) energy=99
t=15923 A0 noop critical=power(0%) energy=92
t=15924 A0 process critical=power(0%) energy=92
