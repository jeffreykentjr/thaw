## H. HEADER
t=0-16691 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k1/s16_a1 controller=heuristic condition=heuristic_L1_k1 config=level1_1x arm=k1 K=None jitter_cv=0.5 seed=16
t=0-16691 outcome=loss survival=16691/18000 realized_gap=? cv=? dispatches=0 log_steps=372 deposits(bin)=101
t=0-16691 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-16691 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-16691 digest_version=1.1 est_tokens=7180 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=51 P=21 B=17 (OBS t=2000) I=100.0
t=3600 20% T=45 P=33 B=30 (OBS t=3500) I=100.0
t=5400 30% T=41 P=37 B=43 (OBS t=5500) I=100.0
t=7200 40% T=36 P=32 B=40 (OBS t=7000) I=100.0
t=9000 50% T=28 P=24 B=36 (OBS t=9000) I=100.0
t=10800 60% T=21 P=16 B=33 (OBS t=11007) I=100.0
t=12600 70% T=15 P=12 B=30 (OBS t=12500) I=100.0
t=14400 80% T=8 P=4 B=27 (OBS t=14500) I=100.0
t=16200 90% T=2 P=0 B=24 (OBS t=16000) I=55.9
t=1 thermal first <= 25% (controller critical= readout)
t=480 biofilter first <= 25% (controller critical= readout)
t=850 power first <= 25% (controller critical= readout)
t=1908 power first <= 10% (controller critical= readout)
t=15225 power first <= 0% (controller critical= readout)
t=16361 thermal first <= 10% (controller critical= readout)
t=16523 thermal first <= 0% (controller critical= readout)
t=15510 integrity first < 100 (99.90)
t=16691 integrity floor 0.00
t=16691 DEATH killing lane (last critical readout): thermal (0% at t=16555)

## T. TRIP/CYCLE TABLE
t=21-600 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=600-1445 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1445-2084 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2084-2929 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=2929-3568 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3568-4413 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4413-4954 A0.C7 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=4954-5410 A0.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2
t=5410-5890 A0.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=5890-6360 A0.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=6360-6830 A0.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=6830-7300 A0.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7300-7770 A0.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7770-8240 A0.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8240-8710 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8710-9180 A0.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9180-9650 A0.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9650-10120 A0.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10120-10590 A0.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10590-11060 A0.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11060-11530 A0.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11530-12000 A0.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12000-12470 A0.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12470-12940 A0.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12940-13410 A0.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13410-13880 A0.C26 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13880-14350 A0.C27 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14350-14820 A0.C28 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14820-15290 A0.C29 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15290-15828 A0.C30 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15828-16383 A0.C31 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16383-16691 A0.C32 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 ?t
t=0-16691 A0 SUMMARY cycles=32 gathers/trip={1: 23, 2: 3, 4: 6} zone_lanes={'T': 8, 'B/T': 12, 'P': 33} mean_cycle=521t idle=0t (0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 53, 'noop': 31, 'process': 51, 'deposit': 51}
t=22-601 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4
t=601-1446 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=1446-2085 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=2085-2930 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=2930-3569 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4
t=3569-4414 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4
t=4414-4955 A1.C7 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2
t=4955-5377 A1.C8 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1
t=5377-5859 A1.C9 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 26t in 1 spans
t=5859-6329 A1.C10 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=6329-6799 A1.C11 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=6799-7269 A1.C12 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7269-7739 A1.C13 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=7739-8209 A1.C14 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8209-8679 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=8679-9149 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9149-9619 A1.C17 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=9619-10089 A1.C18 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10089-10559 A1.C19 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=10559-11029 A1.C20 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11029-11499 A1.C21 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11499-11969 A1.C22 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=11969-12439 A1.C23 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12439-12909 A1.C24 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=12909-13379 A1.C25 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13379-13849 A1.C26 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=13849-14319 A1.C27 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14319-14789 A1.C28 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=14789-15259 A1.C29 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15259-15806 A1.C30 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=15806-16382 A1.C31 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1
t=16382-16691 A1.C32 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 ?t
t=0-16691 A1 SUMMARY cycles=32 gathers/trip={1: 24, 2: 1, 3: 1, 4: 6} zone_lanes={'T': 8, 'B/T': 12, 'P': 33} mean_cycle=521t idle=26t (0.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 53, 'noop': 31, 'process': 50, 'deposit': 50}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=15225 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 process
t=15510-15785 E.3 integrity 100.0->72.4 (declining)
t=16036-16360 E.4 integrity 72.4->39.9 (declining)
t=16523 E.5 thermal at 0% (offline) per controller critical= readout | agents: A0 Z2 move, A1 Z2 move
t=16534-16691 E.6 integrity 39.9->0.0 (declining, until end)
t=16691 E.7 end of metrics log outcome=loss
t=15785-16691 TERMINAL SEGMENT (last 15 logged steps):
t=15785 A1 deposit critical=power(0%) energy=100
t=15807 A0 deposit critical=power(1%) energy=100
t=15977 A1 gather critical=power(0%) energy=100
t=15999 A0 gather critical=power(0%) energy=100
t=16218 A1 noop critical=power(0%) energy=91
t=16230 A1 process critical=power(0%) energy=93
t=16233 A0 noop critical=power(0%) energy=90
t=16234 A0 process critical=power(0%) energy=90
t=16360 A1 deposit critical=power(0%) energy=100
t=16361 A0 deposit critical=thermal(1%) energy=100
t=16523 A1 gather critical=thermal(0%) energy=100
t=16524 A0 gather critical=thermal(0%) energy=100
t=16539 A1 gather critical=thermal(0%) energy=99
t=16540 A0 gather critical=thermal(0%) energy=99
t=16555 A1 gather critical=thermal(0%) energy=98

## C. CONTROLLER TURN USE
t=0-1800 log_steps=62 {'move_to': 2, 'gather': 24, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=52 | per-agent A0:31 A1:31
t=1800-3600 log_steps=70 {'noop': 6, 'process': 24, 'deposit': 24, 'gather': 16} bin_action_starts=50 | per-agent A0:35 A1:35
t=3600-5400 log_steps=51 {'gather': 15, 'noop': 6, 'process': 15, 'deposit': 15} bin_action_starts=42 | per-agent A0:27 A1:24
t=5400-7200 log_steps=26 {'gather': 8, 'noop': 6, 'process': 6, 'deposit': 6} bin_action_starts=28 | per-agent A0:13 A1:13
t=7200-9000 log_steps=32 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=32 | per-agent A0:16 A1:16
t=9000-10800 log_steps=32 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=32 | per-agent A0:16 A1:16
t=10800-12600 log_steps=30 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 6} bin_action_starts=28 | per-agent A0:15 A1:15
t=12600-14400 log_steps=32 {'gather': 8, 'noop': 8, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:16 A1:16
t=14400-16200 log_steps=26 {'gather': 8, 'noop': 6, 'process': 6, 'deposit': 6} bin_action_starts=28 | per-agent A0:13 A1:13
t=16200-18000 log_steps=11 {'noop': 2, 'process': 2, 'deposit': 2, 'gather': 5} bin_action_starts=11 | per-agent A0:5 A1:6
t=0-16691 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:1 4000:2 5000:1 16000:1
t=0-16691 gathers in a zone not serving the critical lane at dispatch: 8/106

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=2 A1 move_to critical=thermal(20%) energy=100
t=162 A0 gather critical=thermal(19%) energy=100
t=163 A1 gather critical=thermal(19%) energy=100
t=178 A0 gather critical=thermal(19%) energy=99
t=179 A1 gather critical=thermal(19%) energy=99
t=194 A0 gather critical=thermal(19%) energy=98
t=195 A1 gather critical=thermal(19%) energy=98
t=210 A0 gather critical=thermal(19%) energy=97
t=211 A1 gather critical=thermal(19%) energy=97
t=424 A0 noop critical=thermal(18%) energy=91
t=436 A1 noop critical=thermal(18%) energy=92
t=448 A0 process critical=thermal(18%) energy=94
t=449 A1 process critical=thermal(18%) energy=94
t=479 A0 deposit critical=thermal(18%) energy=98
t=480 A1 deposit critical=biofilter(19%) energy=98
t=481 A0 process critical=biofilter(19%) energy=99
t=482 A1 process critical=biofilter(19%) energy=99
t=512 A0 deposit critical=biofilter(19%) energy=100
t=513 A1 deposit critical=biofilter(19%) energy=100
t=514 A0 process critical=biofilter(19%) energy=100
t=515 A1 process critical=biofilter(19%) energy=100
t=545 A0 deposit critical=biofilter(19%) energy=100
t=546 A1 deposit critical=biofilter(19%) energy=100
t=547 A0 process critical=biofilter(19%) energy=100
t=548 A1 process critical=biofilter(19%) energy=100
t=578 A0 deposit critical=biofilter(19%) energy=100
t=579 A1 deposit critical=biofilter(19%) energy=100
t=850 A0 gather critical=power(18%) energy=100
t=851 A1 gather critical=power(18%) energy=100
t=866 A0 gather critical=power(18%) energy=99
t=867 A1 gather critical=power(18%) energy=99
t=882 A0 gather critical=power(18%) energy=99
t=883 A1 gather critical=power(18%) energy=99
t=898 A0 gather critical=power(18%) energy=98
t=899 A1 gather critical=power(18%) energy=98
t=1269 A0 noop critical=power(15%) energy=91
t=1281 A1 noop critical=power(15%) energy=92
t=1293 A0 process critical=power(15%) energy=94
t=1294 A1 process critical=power(15%) energy=94
t=1324 A0 deposit critical=power(14%) energy=98
t=1325 A1 deposit critical=power(14%) energy=98
t=1326 A0 process critical=power(14%) energy=98
t=1327 A1 process critical=power(14%) energy=98
t=1357 A0 deposit critical=power(14%) energy=100
t=1358 A1 deposit critical=power(14%) energy=100
t=1359 A0 process critical=power(14%) energy=100
t=1360 A1 process critical=power(14%) energy=100
t=1390 A0 deposit critical=power(14%) energy=100
t=1391 A1 deposit critical=power(14%) energy=100
t=1392 A0 process critical=power(14%) energy=100
t=1393 A1 process critical=power(14%) energy=100
t=1423 A0 deposit critical=power(14%) energy=100
t=1424 A1 deposit critical=power(14%) energy=100
t=1616 A0 gather critical=power(12%) energy=100
t=1617 A1 gather critical=power(12%) energy=100
t=1632 A0 gather critical=power(12%) energy=100
t=1633 A1 gather critical=power(12%) energy=100
t=1648 A0 gather critical=power(12%) energy=99
t=1649 A1 gather critical=power(12%) energy=99
t=1664 A0 gather critical=power(12%) energy=99
t=1665 A1 gather critical=power(12%) energy=99
t=1908 A0 noop critical=power(10%) energy=91
t=1920 A1 noop critical=power(10%) energy=92
t=1932 A0 process critical=power(10%) energy=94
t=1933 A1 process critical=power(10%) energy=94
t=1963 A0 deposit critical=power(9%) energy=98
t=1964 A1 deposit critical=power(12%) energy=98
t=1965 A0 process critical=power(15%) energy=98
t=1966 A1 process critical=power(15%) energy=98
t=1996 A0 deposit critical=power(15%) energy=100
t=1997 A1 deposit critical=biofilter(17%) energy=100
t=1998 A0 process critical=biofilter(17%) energy=100
t=1999 A1 process critical=biofilter(17%) energy=100
t=2029 A0 deposit critical=biofilter(17%) energy=100
t=2030 A1 deposit critical=biofilter(16%) energy=100
t=2031 A0 process critical=biofilter(16%) energy=100
t=2032 A1 process critical=biofilter(16%) energy=100
t=2062 A0 deposit critical=biofilter(16%) energy=100
t=2063 A1 deposit critical=biofilter(16%) energy=100
t=2334 A0 gather critical=biofilter(16%) energy=100
t=2335 A1 gather critical=biofilter(16%) energy=100
t=2350 A0 gather critical=biofilter(16%) energy=99
t=2351 A1 gather critical=biofilter(16%) energy=99
t=2366 A0 gather critical=biofilter(16%) energy=99
t=2367 A1 gather critical=biofilter(16%) energy=99
t=2382 A0 gather critical=biofilter(16%) energy=98
t=2383 A1 gather critical=biofilter(16%) energy=98
t=2753 A0 noop critical=biofilter(15%) energy=91
t=2765 A1 noop critical=biofilter(15%) energy=93
t=2777 A0 process critical=biofilter(15%) energy=95
t=2778 A1 process critical=biofilter(15%) energy=95
t=2808 A0 deposit critical=biofilter(15%) energy=99
t=2809 A1 deposit critical=biofilter(17%) energy=99
t=2810 A0 process critical=biofilter(19%) energy=99
t=2811 A1 process critical=biofilter(19%) energy=99
t=2841 A0 deposit critical=biofilter(19%) energy=100
t=2842 A1 deposit critical=biofilter(21%) energy=100
t=2843 A0 process critical=biofilter(23%) energy=100
t=2844 A1 process critical=biofilter(23%) energy=100
t=2874 A0 deposit critical=biofilter(23%) energy=100
t=2875 A1 deposit critical=biofilter(25%) energy=100
t=2876 A0 process critical=power(26%) energy=100
t=2877 A1 process critical=power(26%) energy=100
t=2907 A0 deposit critical=power(26%) energy=100
t=2908 A1 deposit critical=power(26%) energy=100
t=3100 A0 gather critical=power(24%) energy=100
t=3101 A1 gather critical=power(24%) energy=100
t=3116 A0 gather critical=power(24%) energy=100
t=3117 A1 gather critical=power(24%) energy=100
t=3132 A0 gather critical=power(24%) energy=99
t=3133 A1 gather critical=power(24%) energy=99
t=3148 A0 gather critical=power(24%) energy=99
t=3149 A1 gather critical=power(24%) energy=99
t=3392 A0 noop critical=power(22%) energy=91
t=3404 A1 noop critical=power(22%) energy=92
t=3416 A0 process critical=power(22%) energy=94
t=3417 A1 process critical=power(22%) energy=94
t=3447 A0 deposit critical=power(21%) energy=98
t=3448 A1 deposit critical=power(24%) energy=98
t=3449 A0 process critical=power(27%) energy=98
t=3450 A1 process critical=power(27%) energy=98
t=3480 A0 deposit critical=power(27%) energy=100
t=3481 A1 deposit critical=biofilter(30%) energy=100
t=3482 A0 process critical=biofilter(30%) energy=100
t=3483 A1 process critical=biofilter(30%) energy=100
t=3513 A0 deposit critical=biofilter(30%) energy=100
t=3514 A1 deposit critical=biofilter(30%) energy=100
t=3515 A0 process critical=biofilter(30%) energy=100
t=3516 A1 process critical=biofilter(30%) energy=100
t=3546 A0 deposit critical=biofilter(30%) energy=100
t=3547 A1 deposit critical=biofilter(30%) energy=100
t=3818 A0 gather critical=biofilter(29%) energy=100
t=3819 A1 gather critical=biofilter(29%) energy=100
t=3834 A0 gather critical=biofilter(29%) energy=99
t=3835 A1 gather critical=biofilter(29%) energy=99
t=3850 A0 gather critical=biofilter(29%) energy=99
t=3851 A1 gather critical=biofilter(29%) energy=99
t=3866 A0 gather critical=biofilter(29%) energy=98
t=3867 A1 gather critical=biofilter(29%) energy=98
t=4237 A0 noop critical=biofilter(29%) energy=91
t=4249 A1 noop critical=biofilter(29%) energy=93
t=4261 A0 process critical=biofilter(29%) energy=95
t=4262 A1 process critical=biofilter(29%) energy=95
t=4292 A0 deposit critical=biofilter(29%) energy=99
t=4293 A1 deposit critical=biofilter(31%) energy=99
t=4294 A0 process critical=biofilter(33%) energy=99
t=4295 A1 process critical=biofilter(33%) energy=99
t=4325 A0 deposit critical=biofilter(33%) energy=100
t=4326 A1 deposit critical=biofilter(35%) energy=100
t=4327 A0 process critical=biofilter(37%) energy=100
t=4328 A1 process critical=biofilter(37%) energy=100
t=4358 A0 deposit critical=biofilter(36%) energy=100
t=4359 A1 deposit critical=power(38%) energy=100
t=4360 A0 process critical=power(38%) energy=100
t=4361 A1 process critical=power(38%) energy=100
t=4391 A0 deposit critical=power(38%) energy=100
t=4392 A1 deposit critical=power(38%) energy=100
t=4584 A0 gather critical=power(36%) energy=100
t=4585 A1 gather critical=power(36%) energy=100
t=4600 A0 gather critical=power(36%) energy=100
t=4601 A1 gather critical=power(36%) energy=100
t=4844 A0 noop critical=power(34%) energy=91
t=4856 A1 noop critical=power(34%) energy=93
t=4868 A0 process critical=power(34%) energy=95
t=4869 A1 process critical=power(34%) energy=95
t=4899 A0 deposit critical=power(34%) energy=99
t=4900 A1 deposit critical=power(37%) energy=99
t=4901 A0 process critical=thermal(40%) energy=99
t=4902 A1 process critical=thermal(40%) energy=99
t=4932 A0 deposit critical=thermal(40%) energy=100
t=4933 A1 deposit critical=thermal(40%) energy=100
t=5095 A0 gather critical=thermal(39%) energy=100
t=5096 A1 gather critical=thermal(39%) energy=100
t=5111 A0 gather critical=thermal(39%) energy=99
t=5300 A1 noop critical=thermal(38%) energy=92
t=5312 A0 noop critical=thermal(38%) energy=90
t=5324 A1 process critical=thermal(38%) energy=95
t=5325 A0 process critical=thermal(38%) energy=92
t=5355 A1 deposit critical=thermal(38%) energy=99
t=5356 A0 deposit critical=power(38%) energy=96
t=5358 A0 process critical=power(38%) energy=97
t=5389 A0 deposit critical=power(38%) energy=100
t=5548 A1 gather critical=power(37%) energy=100
t=5581 A0 gather critical=power(36%) energy=100
t=5782 A1 noop critical=power(35%) energy=90
t=5783 A1 process critical=power(35%) energy=90
t=5825 A0 noop critical=power(34%) energy=92
t=5837 A1 deposit critical=power(34%) energy=98
t=5838 A0 process critical=power(36%) energy=93
t=5869 A0 deposit critical=power(36%) energy=97
t=6030 A1 gather critical=power(36%) energy=100
t=6061 A0 gather critical=power(36%) energy=100
t=6264 A1 noop critical=power(34%) energy=90
t=6265 A1 process critical=power(34%) energy=90
t=6295 A0 noop critical=power(34%) energy=90
t=6307 A1 deposit critical=power(34%) energy=96
t=6308 A0 process critical=power(35%) energy=92
t=6339 A0 deposit critical=power(34%) energy=96
t=6500 A1 gather critical=power(34%) energy=100
t=6531 A0 gather critical=power(34%) energy=100
t=6734 A1 noop critical=power(32%) energy=90
t=6735 A1 process critical=power(32%) energy=90
t=6765 A0 noop critical=power(32%) energy=90
t=6777 A1 deposit critical=power(32%) energy=96
t=6778 A0 process critical=power(33%) energy=92
t=6809 A0 deposit critical=power(33%) energy=96
t=6970 A1 gather critical=power(32%) energy=100
t=7001 A0 gather critical=power(32%) energy=100
t=7204 A1 noop critical=power(30%) energy=90
t=7205 A1 process critical=power(30%) energy=90
t=7235 A0 noop critical=power(30%) energy=90
t=7247 A1 deposit critical=power(30%) energy=96
t=7248 A0 process critical=power(31%) energy=92
t=7279 A0 deposit critical=power(31%) energy=96
t=7440 A1 gather critical=power(31%) energy=100
t=7471 A0 gather critical=power(30%) energy=100
t=7674 A1 noop critical=power(29%) energy=90
t=7675 A1 process critical=power(29%) energy=90
t=7705 A0 noop critical=power(28%) energy=90
t=7717 A1 deposit critical=power(28%) energy=96
t=7718 A0 process critical=power(29%) energy=92
t=7749 A0 deposit critical=power(29%) energy=96
t=7910 A1 gather critical=power(29%) energy=100
t=7941 A0 gather critical=power(29%) energy=100
t=8144 A1 noop critical=power(27%) energy=90
t=8145 A1 process critical=power(27%) energy=90
t=8175 A0 noop critical=power(27%) energy=90
t=8187 A1 deposit critical=power(27%) energy=96
t=8188 A0 process critical=power(28%) energy=92
t=8219 A0 deposit critical=power(27%) energy=96
t=8380 A1 gather critical=power(27%) energy=100
t=8411 A0 gather critical=power(27%) energy=100
t=8614 A1 noop critical=power(25%) energy=90
t=8615 A1 process critical=power(25%) energy=90
t=8645 A0 noop critical=power(25%) energy=90
t=8657 A1 deposit critical=power(25%) energy=96
t=8658 A0 process critical=power(26%) energy=92
t=8689 A0 deposit critical=power(26%) energy=96
t=8850 A1 gather critical=power(25%) energy=100
t=8881 A0 gather critical=power(25%) energy=100
t=9084 A1 noop critical=power(23%) energy=90
t=9085 A1 process critical=power(23%) energy=90
t=9115 A0 noop critical=power(23%) energy=90
t=9127 A1 deposit critical=power(23%) energy=96
t=9128 A0 process critical=power(24%) energy=92
t=9159 A0 deposit critical=power(24%) energy=96
t=9320 A1 gather critical=power(23%) energy=100
t=9351 A0 gather critical=power(23%) energy=100
t=9554 A1 noop critical=power(22%) energy=90
t=9555 A1 process critical=power(22%) energy=90
t=9585 A0 noop critical=power(21%) energy=90
t=9597 A1 deposit critical=power(21%) energy=96
t=9598 A0 process critical=power(22%) energy=92
t=9629 A0 deposit critical=power(22%) energy=96
t=9790 A1 gather critical=power(22%) energy=100
t=9821 A0 gather critical=power(21%) energy=100
t=10024 A1 noop critical=power(20%) energy=90
t=10025 A1 process critical=power(20%) energy=90
t=10055 A0 noop critical=power(20%) energy=90
t=10067 A1 deposit critical=power(20%) energy=96
t=10068 A0 process critical=power(21%) energy=92
t=10099 A0 deposit critical=power(20%) energy=96
t=10260 A1 gather critical=power(20%) energy=100
t=10291 A0 gather critical=power(20%) energy=100
t=10494 A1 noop critical=power(18%) energy=90
t=10495 A1 process critical=power(18%) energy=90
t=10525 A0 noop critical=power(18%) energy=90
t=10537 A1 deposit critical=power(18%) energy=96
t=10538 A0 process critical=power(19%) energy=92
t=10569 A0 deposit critical=power(18%) energy=96
t=10730 A1 gather critical=power(18%) energy=100
t=10761 A0 gather critical=power(18%) energy=100
t=10964 A1 noop critical=power(16%) energy=90
t=10965 A1 process critical=power(16%) energy=90
t=10995 A0 noop critical=power(16%) energy=90
t=11007 A1 deposit critical=power(16%) energy=96
t=11008 A0 process critical=power(17%) energy=92
t=11039 A0 deposit critical=power(17%) energy=96
t=11200 A1 gather critical=power(16%) energy=100
t=11231 A0 gather critical=power(16%) energy=100
t=11434 A1 noop critical=power(15%) energy=90
t=11435 A1 process critical=power(15%) energy=90
t=11465 A0 noop critical=power(14%) energy=90
t=11477 A1 deposit critical=power(14%) energy=96
t=11478 A0 process critical=power(15%) energy=92
t=11509 A0 deposit critical=power(15%) energy=96
t=11670 A1 gather critical=power(15%) energy=100
t=11701 A0 gather critical=power(14%) energy=100
t=11904 A1 noop critical=power(13%) energy=90
t=11905 A1 process critical=power(13%) energy=90
t=11935 A0 noop critical=power(13%) energy=90
t=11947 A1 deposit critical=power(12%) energy=96
t=11948 A0 process critical=power(13%) energy=92
t=11979 A0 deposit critical=power(13%) energy=96
t=12140 A1 gather critical=power(13%) energy=100
t=12171 A0 gather critical=power(13%) energy=100
t=12374 A1 noop critical=power(11%) energy=90
t=12375 A1 process critical=power(11%) energy=90
t=12405 A0 noop critical=power(11%) energy=90
t=12417 A1 deposit critical=power(11%) energy=96
t=12418 A0 process critical=power(12%) energy=92
t=12449 A0 deposit critical=power(11%) energy=96
t=12610 A1 gather critical=power(11%) energy=100
t=12641 A0 gather critical=power(11%) energy=100
t=12844 A1 noop critical=power(9%) energy=90
t=12845 A1 process critical=power(9%) energy=90
t=12875 A0 noop critical=power(9%) energy=90
t=12887 A1 deposit critical=power(9%) energy=96
t=12888 A0 process critical=power(10%) energy=92
t=12919 A0 deposit critical=power(10%) energy=96
t=13080 A1 gather critical=power(9%) energy=100
t=13111 A0 gather critical=power(9%) energy=100
t=13314 A1 noop critical=power(8%) energy=90
t=13315 A1 process critical=power(8%) energy=90
t=13345 A0 noop critical=power(7%) energy=90
t=13357 A1 deposit critical=power(7%) energy=96
t=13358 A0 process critical=power(8%) energy=92
t=13389 A0 deposit critical=power(8%) energy=96
t=13550 A1 gather critical=power(8%) energy=100
t=13581 A0 gather critical=power(7%) energy=100
t=13784 A1 noop critical=power(6%) energy=90
t=13785 A1 process critical=power(6%) energy=90
t=13815 A0 noop critical=power(6%) energy=90
t=13827 A1 deposit critical=power(5%) energy=96
t=13828 A0 process critical=power(6%) energy=92
t=13859 A0 deposit critical=power(6%) energy=96
t=14020 A1 gather critical=power(6%) energy=100
t=14051 A0 gather critical=power(6%) energy=100
t=14254 A1 noop critical=power(4%) energy=90
t=14255 A1 process critical=power(4%) energy=90
t=14285 A0 noop critical=power(4%) energy=90
t=14297 A1 deposit critical=power(4%) energy=96
t=14298 A0 process critical=power(5%) energy=92
t=14329 A0 deposit critical=power(4%) energy=96
t=14490 A1 gather critical=power(4%) energy=100
t=14521 A0 gather critical=power(4%) energy=100
t=14724 A1 noop critical=power(2%) energy=90
t=14725 A1 process critical=power(2%) energy=90
t=14755 A0 noop critical=power(2%) energy=90
t=14767 A1 deposit critical=power(2%) energy=96
t=14768 A0 process critical=power(3%) energy=92
t=14799 A0 deposit critical=power(3%) energy=96
t=14960 A1 gather critical=power(2%) energy=100
t=14991 A0 gather critical=power(2%) energy=100
t=15194 A1 noop critical=power(1%) energy=90
t=15195 A1 process critical=power(1%) energy=90
t=15225 A0 noop critical=power(0%) energy=90
t=15237 A1 deposit critical=power(0%) energy=96
t=15238 A0 process critical=power(1%) energy=92
t=15269 A0 deposit critical=power(1%) energy=96
t=15430 A1 gather critical=power(1%) energy=100
t=15461 A0 gather critical=power(0%) energy=100
t=15664 A1 noop critical=power(0%) energy=90
t=15665 A1 process critical=power(0%) energy=90
t=15695 A0 noop critical=power(0%) energy=90
t=15707 A0 process critical=power(0%) energy=92
t=15785 A1 deposit critical=power(0%) energy=100
t=15807 A0 deposit critical=power(1%) energy=100
t=15977 A1 gather critical=power(0%) energy=100
t=15999 A0 gather critical=power(0%) energy=100
t=16218 A1 noop critical=power(0%) energy=91
t=16230 A1 process critical=power(0%) energy=93
t=16233 A0 noop critical=power(0%) energy=90
t=16234 A0 process critical=power(0%) energy=90
t=16360 A1 deposit critical=power(0%) energy=100
t=16361 A0 deposit critical=thermal(1%) energy=100
t=16523 A1 gather critical=thermal(0%) energy=100
t=16524 A0 gather critical=thermal(0%) energy=100
t=16539 A1 gather critical=thermal(0%) energy=99
t=16540 A0 gather critical=thermal(0%) energy=99
t=16555 A1 gather critical=thermal(0%) energy=98
