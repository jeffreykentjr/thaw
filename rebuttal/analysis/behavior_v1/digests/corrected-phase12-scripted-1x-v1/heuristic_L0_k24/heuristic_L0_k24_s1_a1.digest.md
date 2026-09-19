## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k24/s1_a1 controller=heuristic condition=heuristic_L0_k24 config=level0_1x arm=k24 K=24 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=36.92 cv=1.22 dispatches=488 log_steps=422 deposits(bin)=126
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=7313 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=35 P=13 B=17 (OBS t=2025) I=100.0
t=3600 20% T=45 P=27 B=14 (OBS t=3508) I=100.0
t=5400 30% T=37 P=30 B=26 (OBS t=5520) I=100.0
t=7200 40% T=32 P=30 B=38 (OBS t=7003) I=100.0
t=9000 50% T=31 P=33 B=36 (OBS t=9008) I=100.0
t=10800 60% T=32 P=30 B=33 (OBS t=11035) I=100.0
t=12600 70% T=31 P=30 B=30 (OBS t=12507) I=100.0
t=14400 80% T=39 P=24 B=27 (OBS t=14508) I=100.0
t=16200 90% T=60 P=21 B=24 (OBS t=16002) I=100.0
t=18000 100% T=61 P=19 B=25 (OBS t=18004) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=698 biofilter first <= 25% (controller critical= readout)
t=1271 power first <= 25% (controller critical= readout)
t=2402 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1017 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 329t in 5 spans
t=1017-2224 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 266t in 4 spans
t=2224-3291 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 334t in 5 spans
t=3291-4568 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 343t in 4 spans
t=4568-5654 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 301t in 5 spans
t=5654-7047 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 436t in 4 spans
t=7047-8105 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 335t in 4 spans
t=8105-9092 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 301t in 4 spans
t=9092-10094 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 218t in 4 spans
t=10094-10706 A0.C10 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 110t in 3 spans
t=10706-11766 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 294t in 5 spans
t=11766-12723 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 191t in 4 spans
t=12723-13825 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 183t in 4 spans
t=13825-14888 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 266t in 4 spans
t=14888-16038 A0.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 232t in 5 spans
t=16038-16970 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 249t in 5 spans
t=16970-18000 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x3 | deposit x2 | idle 174t in 3 spans
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={2: 1, 4: 16} zone_lanes={'T': 14, 'B/T': 24, 'P': 28} mean_cycle=1058t idle=4562t (25.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 66, 'noop': 17, 'process': 65, 'deposit': 64}
t=60-1083 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 360t in 5 spans
t=1083-2253 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 247t in 5 spans
t=2253-3323 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 363t in 5 spans
t=3323-4586 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 322t in 5 spans
t=4586-5687 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 285t in 4 spans
t=5687-7085 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 412t in 5 spans
t=7085-8142 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 329t in 5 spans
t=8142-9127 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 292t in 5 spans
t=9127-10163 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 280t in 5 spans
t=10163-11135 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 329t in 5 spans
t=11135-12255 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 291t in 5 spans
t=12255-13192 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 149t in 4 spans
t=13192-13784 A1.C13 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 118t in 3 spans
t=13784-15021 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 223t in 4 spans
t=15021-16131 A1.C15 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 215t in 4 spans
t=16131-17050 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 191t in 3 spans
t=17050-18000 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x1 | idle 55t in 1 spans
t=0-18000 A1 SUMMARY cycles=17 gathers/trip={2: 1, 4: 16} zone_lanes={'T': 14, 'B/T': 24, 'P': 28} mean_cycle=1055t idle=4501t (25.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 66, 'noop': 17, 'process': 63, 'deposit': 62}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17477-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17477 A1 gather critical=biofilter(22%) energy=99
t=17511 A1 gather critical=biofilter(22%) energy=98
t=17747 A0 noop critical=power(21%) energy=91
t=17783 A0 process critical=power(21%) energy=96
t=17831 A0 deposit critical=power(20%) energy=100
t=17850 A0 process critical=power(20%) energy=100
t=17899 A1 noop critical=power(20%) energy=92
t=17918 A0 deposit critical=power(20%) energy=100
t=17954 A1 process critical=power(20%) energy=100
t=17981 A0 process critical=power(19%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=37 {'move_to': 2, 'gather': 16, 'noop': 3, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:19 A1:18
t=1800-3600 log_steps=47 {'process': 16, 'noop': 3, 'deposit': 16, 'gather': 12} bin_action_starts=34 | per-agent A0:24 A1:23
t=3600-5400 log_steps=39 {'gather': 12, 'noop': 4, 'process': 12, 'deposit': 11} bin_action_starts=30 | per-agent A0:19 A1:20
t=5400-7200 log_steps=35 {'process': 12, 'deposit': 13, 'gather': 8, 'noop': 2} bin_action_starts=26 | per-agent A0:17 A1:18
t=7200-9000 log_steps=47 {'gather': 16, 'noop': 4, 'process': 14, 'deposit': 13} bin_action_starts=36 | per-agent A0:24 A1:23
t=9000-10800 log_steps=46 {'deposit': 14, 'process': 14, 'gather': 14, 'noop': 4} bin_action_starts=37 | per-agent A0:22 A1:24
t=10800-12600 log_steps=46 {'deposit': 14, 'process': 13, 'gather': 16, 'noop': 3} bin_action_starts=35 | per-agent A0:24 A1:22
t=12600-14400 log_steps=39 {'process': 11, 'deposit': 11, 'noop': 3, 'gather': 14} bin_action_starts=34 | per-agent A0:19 A1:20
t=14400-16200 log_steps=44 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 8} bin_action_starts=30 | per-agent A0:22 A1:22
t=16200-18000 log_steps=42 {'gather': 16, 'noop': 4, 'process': 12, 'deposit': 10} bin_action_starts=34 | per-agent A0:23 A1:19
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 3000:1 4000:1 5000:1 6000:1 7000:1 9000:2 10000:1 12000:5 13000:2 14000:3 15000:1 16000:1 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 25/132

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=40 A1 move_to critical=thermal(20%) energy=100
t=168 A0 gather critical=thermal(19%) energy=100
t=201 A1 gather critical=thermal(19%) energy=100
t=227 A0 gather critical=thermal(19%) energy=99
t=258 A1 gather critical=thermal(19%) energy=99
t=271 A0 gather critical=thermal(19%) energy=98
t=295 A1 gather critical=thermal(19%) energy=98
t=318 A0 gather critical=thermal(19%) energy=97
t=324 A1 gather critical=thermal(19%) energy=97
t=548 A0 noop critical=thermal(18%) energy=90
t=583 A1 noop critical=thermal(18%) energy=91
t=603 A0 process critical=thermal(18%) energy=98
t=630 A1 process critical=thermal(18%) energy=98
t=666 A0 deposit critical=thermal(18%) energy=100
t=698 A1 deposit critical=biofilter(19%) energy=100
t=724 A0 process critical=biofilter(19%) energy=100
t=735 A1 process critical=biofilter(19%) energy=100
t=764 A0 deposit critical=biofilter(19%) energy=100
t=789 A0 process critical=biofilter(19%) energy=100
t=822 A1 deposit critical=biofilter(19%) energy=100
t=849 A0 deposit critical=biofilter(19%) energy=100
t=886 A1 process critical=biofilter(18%) energy=100
t=909 A0 process critical=biofilter(18%) energy=100
t=935 A1 deposit critical=biofilter(18%) energy=100
t=967 A1 process critical=biofilter(18%) energy=100
t=978 A0 deposit critical=biofilter(18%) energy=100
t=1015 A1 deposit critical=biofilter(18%) energy=100
t=1271 A0 gather critical=power(17%) energy=100
t=1290 A0 gather critical=power(17%) energy=99
t=1329 A0 gather critical=power(17%) energy=99
t=1370 A1 gather critical=power(17%) energy=100
t=1378 A0 gather critical=power(17%) energy=98
t=1386 A1 gather critical=power(16%) energy=99
t=1442 A1 gather critical=power(16%) energy=99
t=1468 A1 gather critical=power(16%) energy=98
t=1797 A0 noop critical=power(14%) energy=95
t=1826 A0 process critical=power(14%) energy=100
t=1866 A1 noop critical=power(14%) energy=93
t=1888 A0 deposit critical=power(13%) energy=100
t=1906 A1 process critical=power(13%) energy=99
t=1935 A0 process critical=power(13%) energy=100
t=1960 A1 deposit critical=power(13%) energy=100
t=1986 A1 process critical=power(13%) energy=100
t=1995 A0 deposit critical=power(13%) energy=100
t=2025 A0 process critical=power(13%) energy=100
t=2042 A1 deposit critical=power(12%) energy=100
t=2043 A1 process critical=power(12%) energy=100
t=2064 A0 deposit critical=power(12%) energy=100
t=2076 A0 process critical=power(12%) energy=100
t=2094 A1 deposit critical=power(12%) energy=100
t=2116 A1 process critical=power(12%) energy=100
t=2155 A0 deposit critical=power(12%) energy=100
t=2180 A1 deposit critical=power(12%) energy=100
t=2402 A0 gather critical=power(10%) energy=100
t=2434 A1 gather critical=power(10%) energy=100
t=2451 A0 gather critical=power(10%) energy=100
t=2472 A1 gather critical=power(10%) energy=100
t=2482 A0 gather critical=power(10%) energy=99
t=2506 A1 gather critical=power(10%) energy=99
t=2523 A0 gather critical=power(9%) energy=99
t=2556 A1 gather critical=power(9%) energy=99
t=2817 A0 noop critical=power(8%) energy=94
t=2820 A1 noop critical=power(8%) energy=92
t=2843 A0 process critical=power(8%) energy=98
t=2890 A1 process critical=power(7%) energy=100
t=2912 A0 deposit critical=power(7%) energy=100
t=2932 A0 process critical=power(10%) energy=100
t=2958 A1 deposit critical=power(10%) energy=100
t=2982 A1 process critical=power(13%) energy=100
t=3006 A0 deposit critical=power(13%) energy=100
t=3021 A0 process critical=biofilter(15%) energy=100
t=3058 A1 deposit critical=biofilter(15%) energy=100
t=3093 A0 deposit critical=biofilter(15%) energy=100
t=3114 A1 process critical=biofilter(15%) energy=100
t=3142 A0 process critical=biofilter(15%) energy=100
t=3174 A1 deposit critical=biofilter(15%) energy=100
t=3210 A0 deposit critical=biofilter(14%) energy=100
t=3239 A1 process critical=biofilter(14%) energy=100
t=3292 A1 deposit critical=biofilter(14%) energy=100
t=3548 A0 gather critical=biofilter(14%) energy=100
t=3564 A0 gather critical=biofilter(14%) energy=99
t=3587 A1 gather critical=biofilter(14%) energy=100
t=3594 A0 gather critical=biofilter(14%) energy=99
t=3604 A1 gather critical=biofilter(14%) energy=99
t=3630 A0 gather critical=biofilter(14%) energy=98
t=3654 A1 gather critical=biofilter(14%) energy=99
t=3729 A1 gather critical=biofilter(14%) energy=98
t=4068 A0 noop critical=biofilter(13%) energy=95
t=4085 A0 process critical=biofilter(13%) energy=97
t=4124 A1 noop critical=biofilter(13%) energy=92
t=4157 A0 deposit critical=biofilter(13%) energy=100
t=4185 A1 process critical=biofilter(15%) energy=100
t=4233 A0 process critical=biofilter(15%) energy=100
t=4252 A1 deposit critical=biofilter(15%) energy=100
t=4268 A1 process critical=biofilter(17%) energy=100
t=4314 A0 deposit critical=biofilter(17%) energy=100
t=4327 A1 deposit critical=biofilter(19%) energy=100
t=4377 A0 process critical=biofilter(20%) energy=100
t=4401 A1 process critical=biofilter(20%) energy=100
t=4413 A0 deposit critical=biofilter(20%) energy=100
t=4437 A0 process critical=power(22%) energy=100
t=4463 A1 deposit critical=power(22%) energy=100
t=4489 A1 process critical=power(21%) energy=100
t=4511 A0 deposit critical=power(21%) energy=100
t=4549 A1 deposit critical=power(21%) energy=100
t=4741 A0 gather critical=power(20%) energy=100
t=4782 A1 gather critical=power(20%) energy=100
t=4799 A0 gather critical=power(19%) energy=100
t=4826 A1 gather critical=power(19%) energy=100
t=4864 A0 gather critical=power(19%) energy=99
t=4899 A1 gather critical=power(19%) energy=99
t=4919 A0 gather critical=power(19%) energy=99
t=4957 A1 gather critical=power(19%) energy=99
t=5213 A0 noop critical=power(17%) energy=93
t=5244 A1 noop critical=power(17%) energy=91
t=5258 A0 process critical=power(17%) energy=99
t=5262 A1 process critical=power(17%) energy=93
t=5296 A0 deposit critical=power(16%) energy=100
t=5315 A1 deposit critical=power(19%) energy=100
t=5353 A0 process critical=power(22%) energy=100
t=5365 A1 process critical=power(22%) energy=100
t=5393 A0 deposit critical=power(22%) energy=100
t=5419 A0 process critical=power(25%) energy=100
t=5462 A1 deposit critical=power(24%) energy=100
t=5492 A0 deposit critical=biofilter(27%) energy=100
t=5520 A1 process critical=biofilter(26%) energy=100
t=5551 A0 process critical=biofilter(26%) energy=100
t=5571 A1 deposit critical=biofilter(26%) energy=100
t=5596 A1 process critical=biofilter(26%) energy=100
t=5604 A0 deposit critical=biofilter(26%) energy=100
t=5648 A1 deposit critical=biofilter(26%) energy=100
t=5907 A0 gather critical=biofilter(26%) energy=100
t=5933 A0 gather critical=biofilter(26%) energy=99
t=5979 A1 gather critical=biofilter(26%) energy=100
t=6014 A0 gather critical=biofilter(26%) energy=99
t=6043 A1 gather critical=biofilter(26%) energy=99
t=6045 A0 gather critical=biofilter(26%) energy=98
t=6060 A1 gather critical=biofilter(26%) energy=99
t=6124 A1 gather critical=biofilter(25%) energy=98
t=6450 A0 noop critical=biofilter(25%) energy=91
t=6471 A0 process critical=biofilter(25%) energy=94
t=6533 A1 noop critical=biofilter(25%) energy=95
t=6574 A0 deposit critical=biofilter(25%) energy=100
t=6607 A1 process critical=biofilter(27%) energy=100
t=6633 A0 process critical=biofilter(27%) energy=100
t=6670 A1 deposit critical=biofilter(26%) energy=100
t=6693 A0 deposit critical=biofilter(28%) energy=100
t=6722 A1 process critical=biofilter(30%) energy=100
t=6751 A0 process critical=biofilter(30%) energy=100
t=6776 A1 deposit critical=biofilter(30%) energy=100
t=6820 A1 process critical=power(31%) energy=100
t=6865 A0 deposit critical=power(31%) energy=100
t=6905 A1 deposit critical=power(31%) energy=100
t=6906 A0 process critical=power(31%) energy=100
t=6952 A1 process critical=power(30%) energy=100
t=6984 A0 deposit critical=power(30%) energy=100
t=7003 A1 deposit critical=power(30%) energy=100
t=7221 A0 gather critical=power(29%) energy=100
t=7244 A0 gather critical=power(28%) energy=100
t=7257 A1 gather critical=power(28%) energy=100
t=7274 A0 gather critical=power(28%) energy=99
t=7296 A1 gather critical=power(28%) energy=100
t=7324 A0 gather critical=power(28%) energy=99
t=7375 A1 gather critical=power(28%) energy=99
t=7413 A1 gather critical=power(27%) energy=99
t=7613 A0 noop critical=power(26%) energy=91
t=7652 A0 process critical=power(26%) energy=97
t=7673 A1 noop critical=power(26%) energy=92
t=7705 A1 process critical=power(26%) energy=97
t=7737 A0 deposit critical=power(25%) energy=100
t=7766 A1 deposit critical=power(28%) energy=100
t=7803 A0 process critical=thermal(29%) energy=100
t=7826 A1 process critical=thermal(29%) energy=100
t=7840 A0 deposit critical=thermal(29%) energy=100
t=7850 A0 process critical=thermal(29%) energy=100
t=7885 A1 deposit critical=thermal(28%) energy=100
t=7905 A0 deposit critical=thermal(28%) energy=100
t=7925 A1 process critical=thermal(28%) energy=100
t=7959 A0 process critical=thermal(28%) energy=100
t=7974 A1 deposit critical=thermal(28%) energy=100
t=8019 A1 process critical=thermal(28%) energy=100
t=8051 A0 deposit critical=thermal(28%) energy=100
t=8069 A1 deposit critical=thermal(28%) energy=100
t=8251 A0 gather critical=thermal(27%) energy=100
t=8271 A0 gather critical=thermal(27%) energy=99
t=8294 A1 gather critical=thermal(27%) energy=100
t=8333 A0 gather critical=thermal(27%) energy=98
t=8365 A1 gather critical=thermal(27%) energy=99
t=8384 A0 gather critical=thermal(27%) energy=97
t=8429 A1 gather critical=thermal(26%) energy=98
t=8455 A1 gather critical=thermal(26%) energy=97
t=8650 A0 noop critical=thermal(26%) energy=94
t=8651 A0 process critical=thermal(26%) energy=94
t=8695 A1 noop critical=thermal(25%) energy=92
t=8730 A0 deposit critical=thermal(25%) energy=100
t=8763 A1 process critical=thermal(27%) energy=100
t=8796 A0 process critical=thermal(27%) energy=100
t=8815 A1 deposit critical=thermal(27%) energy=100
t=8844 A1 process critical=thermal(28%) energy=100
t=8864 A0 deposit critical=thermal(28%) energy=100
t=8891 A0 process critical=thermal(30%) energy=100
t=8913 A1 deposit critical=thermal(30%) energy=100
t=8927 A1 process critical=thermal(31%) energy=100
t=8975 A0 deposit critical=thermal(30%) energy=100
t=9008 A1 deposit critical=thermal(31%) energy=100
t=9009 A0 process critical=thermal(32%) energy=100
t=9044 A1 process critical=thermal(32%) energy=100
t=9051 A0 deposit critical=thermal(32%) energy=100
t=9089 A1 deposit critical=power(32%) energy=100
t=9277 A0 gather critical=power(31%) energy=100
t=9306 A1 gather critical=power(31%) energy=100
t=9338 A0 gather critical=power(31%) energy=100
t=9351 A1 gather critical=power(30%) energy=100
t=9366 A0 gather critical=power(30%) energy=99
t=9397 A1 gather critical=power(30%) energy=99
t=9421 A0 gather critical=power(30%) energy=99
t=9448 A1 gather critical=power(30%) energy=99
t=9719 A0 noop critical=power(28%) energy=94
t=9743 A1 noop critical=power(28%) energy=96
t=9768 A0 process critical=power(28%) energy=100
t=9778 A1 process critical=power(28%) energy=100
t=9799 A0 deposit critical=power(28%) energy=100
t=9815 A0 process critical=power(31%) energy=100
t=9829 A1 deposit critical=power(31%) energy=100
t=9845 A1 process critical=thermal(31%) energy=100
t=9851 A0 deposit critical=thermal(31%) energy=100
t=9876 A0 process critical=thermal(31%) energy=100
t=9914 A1 deposit critical=thermal(31%) energy=100
t=9930 A0 deposit critical=thermal(31%) energy=100
t=9955 A1 process critical=thermal(31%) energy=100
t=9966 A0 process critical=thermal(31%) energy=100
t=9998 A1 deposit critical=thermal(31%) energy=100
t=10044 A0 deposit critical=thermal(30%) energy=100
t=10053 A1 process critical=thermal(30%) energy=100
t=10115 A1 deposit critical=thermal(30%) energy=100
t=10267 A0 gather critical=thermal(30%) energy=100
t=10299 A0 gather critical=thermal(29%) energy=99
t=10316 A1 gather critical=thermal(29%) energy=100
t=10334 A1 gather critical=thermal(29%) energy=99
t=10382 A1 gather critical=thermal(29%) energy=98
t=10405 A1 gather critical=thermal(29%) energy=97
t=10516 A0 noop critical=thermal(29%) energy=90
t=10544 A0 process critical=thermal(28%) energy=94
t=10576 A0 deposit critical=thermal(28%) energy=99
t=10603 A0 process critical=thermal(29%) energy=100
t=10642 A0 deposit critical=thermal(29%) energy=100
t=10666 A1 noop critical=thermal(30%) energy=93
t=10702 A1 process critical=thermal(30%) energy=98
t=10761 A1 deposit critical=thermal(30%) energy=100
t=10795 A1 process critical=thermal(31%) energy=100
t=10836 A1 deposit critical=thermal(30%) energy=100
t=10893 A1 process critical=power(31%) energy=100
t=10926 A0 gather critical=power(31%) energy=100
t=10956 A1 deposit critical=power(31%) energy=100
t=10964 A0 gather critical=power(31%) energy=99
t=10985 A1 process critical=power(30%) energy=100
t=11035 A0 gather critical=power(30%) energy=98
t=11065 A1 deposit critical=power(30%) energy=100
t=11087 A0 gather critical=power(30%) energy=97
t=11332 A0 noop critical=power(28%) energy=93
t=11374 A1 gather critical=power(28%) energy=100
t=11417 A0 process critical=power(28%) energy=100
t=11447 A1 gather critical=power(28%) energy=100
t=11469 A0 deposit critical=power(27%) energy=100
t=11483 A1 gather critical=power(27%) energy=99
t=11500 A0 process critical=power(27%) energy=100
t=11531 A1 gather critical=power(27%) energy=99
t=11562 A0 deposit critical=power(27%) energy=100
t=11630 A0 process critical=power(26%) energy=100
t=11662 A0 deposit critical=power(26%) energy=100
t=11686 A0 process critical=power(26%) energy=100
t=11733 A0 deposit critical=power(26%) energy=100
t=11824 A1 noop critical=power(25%) energy=92
t=11863 A1 process critical=power(25%) energy=98
t=11925 A1 deposit critical=power(25%) energy=100
t=11949 A1 process critical=power(28%) energy=100
t=11991 A0 gather critical=power(27%) energy=100
t=12021 A1 deposit critical=power(27%) energy=100
t=12024 A0 gather critical=power(29%) energy=100
t=12063 A1 process critical=power(29%) energy=100
t=12085 A0 gather critical=power(29%) energy=99
t=12111 A1 deposit critical=power(29%) energy=100
t=12137 A0 gather critical=power(29%) energy=99
t=12146 A1 process critical=power(29%) energy=100
t=12194 A1 deposit critical=power(29%) energy=100
t=12391 A0 noop critical=power(29%) energy=91
t=12392 A0 process critical=power(29%) energy=91
t=12425 A0 deposit critical=power(29%) energy=95
t=12460 A0 process critical=power(29%) energy=100
t=12475 A1 gather critical=power(29%) energy=100
t=12494 A0 deposit critical=power(29%) energy=100
t=12507 A1 gather critical=power(30%) energy=100
t=12531 A0 process critical=power(30%) energy=100
t=12555 A1 gather critical=power(30%) energy=99
t=12579 A0 deposit critical=power(30%) energy=100
t=12591 A1 gather critical=biofilter(30%) energy=99
t=12620 A0 process critical=biofilter(30%) energy=100
t=12675 A0 deposit critical=power(30%) energy=100
t=12892 A1 noop critical=thermal(30%) energy=94
t=12903 A1 process critical=thermal(30%) energy=96
t=12940 A1 deposit critical=power(29%) energy=100
t=12963 A1 process critical=thermal(29%) energy=100
t=12993 A0 gather critical=thermal(29%) energy=100
t=13006 A1 deposit critical=thermal(29%) energy=100
t=13029 A1 process critical=thermal(29%) energy=100
t=13030 A0 gather critical=thermal(29%) energy=99
t=13052 A0 gather critical=thermal(29%) energy=99
t=13083 A1 deposit critical=thermal(29%) energy=100
t=13096 A0 gather critical=thermal(29%) energy=98
t=13110 A1 process critical=thermal(29%) energy=100
t=13158 A1 deposit critical=thermal(29%) energy=100
t=13347 A1 gather critical=thermal(28%) energy=100
t=13371 A1 gather critical=thermal(28%) energy=99
t=13485 A0 noop critical=thermal(27%) energy=90
t=13521 A0 process critical=thermal(27%) energy=95
t=13559 A0 deposit critical=thermal(27%) energy=100
t=13568 A0 process critical=biofilter(29%) energy=100
t=13586 A1 noop critical=biofilter(29%) energy=93
t=13618 A1 process critical=biofilter(29%) energy=97
t=13636 A0 deposit critical=biofilter(28%) energy=100
t=13637 A0 process critical=biofilter(28%) energy=100
t=13654 A1 deposit critical=biofilter(28%) energy=100
t=13676 A1 process critical=biofilter(28%) energy=100
t=13707 A0 deposit critical=biofilter(28%) energy=100
t=13719 A1 deposit critical=biofilter(28%) energy=100
t=13739 A0 process critical=biofilter(28%) energy=100
t=13791 A0 deposit critical=power(28%) energy=100
t=14021 A0 gather critical=power(27%) energy=100
t=14052 A1 gather critical=power(27%) energy=100
t=14070 A0 gather critical=power(26%) energy=100
t=14114 A1 gather critical=power(26%) energy=99
t=14148 A0 gather critical=power(26%) energy=99
t=14161 A1 gather critical=power(26%) energy=99
t=14183 A0 gather critical=power(26%) energy=99
t=14187 A1 gather critical=power(26%) energy=98
t=14465 A0 noop critical=power(24%) energy=94
t=14508 A0 process critical=power(24%) energy=100
t=14539 A0 deposit critical=power(24%) energy=100
t=14555 A0 process critical=power(26%) energy=100
t=14638 A1 noop critical=power(26%) energy=96
t=14656 A0 deposit critical=power(26%) energy=100
t=14658 A1 process critical=biofilter(27%) energy=99
t=14707 A0 process critical=power(27%) energy=100
t=14736 A1 deposit critical=power(26%) energy=100
t=14752 A1 process critical=power(26%) energy=100
t=14769 A0 deposit critical=power(26%) energy=100
t=14775 A0 process critical=biofilter(27%) energy=100
t=14807 A1 deposit critical=biofilter(26%) energy=100
t=14833 A0 deposit critical=biofilter(26%) energy=100
t=14849 A1 process critical=biofilter(26%) energy=100
t=14887 A1 deposit critical=biofilter(26%) energy=100
t=14924 A1 process critical=biofilter(26%) energy=100
t=14987 A1 deposit critical=biofilter(26%) energy=100
t=15152 A0 gather critical=power(26%) energy=100
t=15202 A0 gather critical=power(26%) energy=99
t=15227 A0 gather critical=power(25%) energy=99
t=15270 A0 gather critical=power(25%) energy=98
t=15292 A1 gather critical=power(25%) energy=100
t=15339 A1 gather critical=power(25%) energy=99
t=15370 A1 gather critical=power(24%) energy=99
t=15388 A1 gather critical=power(24%) energy=98
t=15666 A0 noop critical=power(23%) energy=91
t=15704 A0 process critical=power(22%) energy=97
t=15740 A0 deposit critical=power(22%) energy=100
t=15774 A1 noop critical=power(22%) energy=92
t=15805 A0 process critical=power(22%) energy=100
t=15817 A1 process critical=power(22%) energy=98
t=15841 A0 deposit critical=power(22%) energy=100
t=15869 A0 process critical=power(21%) energy=100
t=15901 A1 deposit critical=power(21%) energy=100
t=15931 A0 deposit critical=power(21%) energy=100
t=15943 A1 process critical=power(21%) energy=100
t=15960 A0 process critical=power(21%) energy=100
t=15980 A1 deposit critical=power(21%) energy=100
t=16002 A1 process critical=power(21%) energy=100
t=16016 A0 deposit critical=power(21%) energy=100
t=16055 A1 deposit critical=power(20%) energy=100
t=16079 A1 process critical=power(20%) energy=100
t=16110 A1 deposit critical=power(20%) energy=100
t=16220 A0 gather critical=power(19%) energy=100
t=16244 A0 gather critical=power(19%) energy=100
t=16261 A0 gather critical=power(19%) energy=99
t=16287 A0 gather critical=power(19%) energy=99
t=16310 A1 gather critical=power(19%) energy=100
t=16383 A1 gather critical=power(18%) energy=100
t=16418 A1 gather critical=power(18%) energy=99
t=16446 A1 gather critical=power(18%) energy=99
t=16581 A0 noop critical=power(17%) energy=92
t=16606 A0 process critical=power(17%) energy=95
t=16653 A0 deposit critical=power(17%) energy=100
t=16676 A0 process critical=power(19%) energy=100
t=16706 A1 noop critical=power(19%) energy=90
t=16732 A0 deposit critical=power(19%) energy=100
t=16758 A1 process critical=power(21%) energy=98
t=16769 A0 process critical=power(21%) energy=100
t=16793 A1 deposit critical=power(21%) energy=100
t=16796 A1 process critical=power(22%) energy=100
t=16814 A0 deposit critical=power(22%) energy=100
t=16828 A0 process critical=power(23%) energy=100
t=16830 A1 deposit critical=power(23%) energy=100
t=16831 A1 process critical=biofilter(23%) energy=100
t=16866 A0 deposit critical=biofilter(23%) energy=100
t=16916 A1 deposit critical=biofilter(23%) energy=100
t=16965 A1 process critical=biofilter(23%) energy=100
t=17010 A1 deposit critical=biofilter(23%) energy=100
t=17223 A0 gather critical=biofilter(22%) energy=100
t=17243 A0 gather critical=biofilter(22%) energy=99
t=17268 A0 gather critical=biofilter(22%) energy=99
t=17296 A0 gather critical=biofilter(22%) energy=98
t=17353 A1 gather critical=biofilter(22%) energy=100
t=17439 A1 gather critical=biofilter(22%) energy=99
t=17477 A1 gather critical=biofilter(22%) energy=99
t=17511 A1 gather critical=biofilter(22%) energy=98
t=17747 A0 noop critical=power(21%) energy=91
t=17783 A0 process critical=power(21%) energy=96
t=17831 A0 deposit critical=power(20%) energy=100
t=17850 A0 process critical=power(20%) energy=100
t=17899 A1 noop critical=power(20%) energy=92
t=17918 A0 deposit critical=power(20%) energy=100
t=17954 A1 process critical=power(20%) energy=100
t=17981 A0 process critical=power(19%) energy=100
