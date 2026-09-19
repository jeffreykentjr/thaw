## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k24/s30_a1 controller=heuristic condition=heuristic_L0_k24 config=level0_1x arm=k24 K=24 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=36.63 cv=1.24 dispatches=491 log_steps=425 deposits(bin)=128
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=7309 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=29 P=13 B=17 (OBS t=2026) I=100.0
t=3600 20% T=45 P=27 B=14 (OBS t=3506) I=100.0
t=5400 30% T=37 P=39 B=27 (OBS t=5508) I=100.0
t=7200 40% T=32 P=30 B=40 (OBS t=7032) I=100.0
t=9000 50% T=34 P=32 B=36 (OBS t=9025) I=100.0
t=10800 60% T=36 P=29 B=33 (OBS t=11005) I=100.0
t=12600 70% T=30 P=31 B=30 (OBS t=12514) I=100.0
t=14400 80% T=35 P=30 B=35 (OBS t=14529) I=100.0
t=16200 90% T=29 P=29 B=32 (OBS t=16031) I=100.0
t=18000 100% T=30 P=28 B=29 (OBS t=18011) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=724 biofilter first <= 25% (controller critical= readout)
t=1361 power first <= 25% (controller critical= readout)
t=2379 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1087 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 280t in 4 spans
t=1087-2374 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 355t in 5 spans
t=2374-3376 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 267t in 5 spans
t=3376-4580 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 236t in 4 spans
t=4580-5471 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 190t in 5 spans
t=5471-6744 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 345t in 5 spans
t=6744-7787 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 328t in 5 spans
t=7787-8818 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 334t in 4 spans
t=8818-9983 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 377t in 5 spans
t=9983-10955 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 234t in 3 spans
t=10955-11976 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 290t in 4 spans
t=11976-13377 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 464t in 5 spans
t=13377-14405 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 253t in 4 spans
t=14405-15424 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 247t in 4 spans
t=15424-16312 A0.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 193t in 4 spans
t=16312-17442 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 343t in 4 spans
t=17442-18000 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 16, 'B/T': 16, 'P': 36} mean_cycle=1058t idle=4736t (26.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 68, 'noop': 16, 'process': 64, 'deposit': 64}
t=35-1106 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 275t in 4 spans
t=1106-2421 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 364t in 5 spans
t=2421-3408 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 236t in 4 spans
t=3408-4626 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 248t in 5 spans
t=4626-5528 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 197t in 5 spans
t=5528-6792 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 293t in 4 spans
t=6792-7837 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 297t in 4 spans
t=7837-8846 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 356t in 5 spans
t=8846-10031 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 416t in 5 spans
t=10031-10995 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 265t in 5 spans
t=10995-11982 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 188t in 3 spans
t=11982-13412 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 424t in 4 spans
t=13412-14513 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 269t in 4 spans
t=14513-15520 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 248t in 4 spans
t=15520-16431 A1.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 199t in 4 spans
t=16431-17037 A1.C16 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 73t in 1 spans
t=17037-18000 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x3 | idle 184t in 4 spans
t=0-18000 A1 SUMMARY cycles=17 gathers/trip={1: 1, 4: 16} zone_lanes={'T': 16, 'B/T': 16, 'P': 33} mean_cycle=1057t idle=4532t (25.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 65, 'noop': 17, 'process': 65, 'deposit': 64}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17676-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17676 A1 noop critical=power(26%) energy=92
t=17696 A0 gather critical=power(26%) energy=99
t=17712 A1 process critical=power(26%) energy=97
t=17739 A0 gather critical=power(26%) energy=99
t=17761 A1 deposit critical=power(26%) energy=100
t=17829 A1 process critical=power(27%) energy=100
t=17867 A1 deposit critical=power(27%) energy=100
t=17892 A1 process critical=power(28%) energy=100
t=17938 A1 deposit critical=power(28%) energy=100
t=17950 A1 process critical=power(29%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=44 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 8} bin_action_starts=30 | per-agent A0:22 A1:22
t=3600-5400 log_steps=48 {'gather': 16, 'noop': 4, 'process': 15, 'deposit': 13} bin_action_starts=37 | per-agent A0:25 A1:23
t=5400-7200 log_steps=38 {'deposit': 11, 'process': 9, 'gather': 16, 'noop': 2} bin_action_starts=33 | per-agent A0:18 A1:20
t=7200-9000 log_steps=45 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 9} bin_action_starts=31 | per-agent A0:23 A1:22
t=9000-10800 log_steps=47 {'gather': 15, 'noop': 4, 'process': 15, 'deposit': 13} bin_action_starts=36 | per-agent A0:24 A1:23
t=10800-12600 log_steps=38 {'deposit': 11, 'process': 9, 'gather': 16, 'noop': 2} bin_action_starts=33 | per-agent A0:18 A1:20
t=12600-14400 log_steps=41 {'noop': 4, 'process': 15, 'deposit': 14, 'gather': 8} bin_action_starts=28 | per-agent A0:22 A1:19
t=14400-16200 log_steps=48 {'deposit': 14, 'process': 14, 'gather': 16, 'noop': 4} bin_action_starts=37 | per-agent A0:24 A1:24
t=16200-18000 log_steps=40 {'process': 12, 'deposit': 12, 'gather': 13, 'noop': 3} bin_action_starts=33 | per-agent A0:19 A1:21
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 3000:1 4000:1 5000:1 6000:1 7000:1 8000:1 9000:1 10000:1 11000:1 12000:2 15000:3 16000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 8/133

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=15 A1 move_to critical=thermal(20%) energy=100
t=164 A0 gather critical=thermal(19%) energy=100
t=208 A1 gather critical=thermal(19%) energy=100
t=245 A0 gather critical=thermal(19%) energy=99
t=268 A1 gather critical=thermal(19%) energy=99
t=330 A0 gather critical=thermal(19%) energy=98
t=352 A1 gather critical=thermal(19%) energy=98
t=376 A0 gather critical=thermal(19%) energy=97
t=405 A1 gather critical=thermal(18%) energy=97
t=644 A0 noop critical=thermal(18%) energy=91
t=671 A0 process critical=thermal(17%) energy=95
t=685 A1 noop critical=thermal(17%) energy=91
t=691 A1 process critical=thermal(17%) energy=92
t=716 A0 deposit critical=thermal(17%) energy=100
t=724 A0 process critical=biofilter(19%) energy=100
t=728 A1 deposit critical=biofilter(19%) energy=97
t=763 A1 process critical=biofilter(19%) energy=100
t=796 A0 deposit critical=biofilter(19%) energy=100
t=812 A1 deposit critical=biofilter(19%) energy=100
t=857 A0 process critical=biofilter(19%) energy=100
t=888 A1 process critical=biofilter(18%) energy=100
t=906 A0 deposit critical=biofilter(18%) energy=100
t=938 A0 process critical=biofilter(18%) energy=100
t=966 A1 deposit critical=biofilter(18%) energy=100
t=982 A1 process critical=biofilter(18%) energy=100
t=1025 A0 deposit critical=biofilter(18%) energy=100
t=1032 A1 deposit critical=biofilter(18%) energy=100
t=1361 A0 gather critical=power(17%) energy=100
t=1398 A1 gather critical=power(16%) energy=100
t=1417 A0 gather critical=power(16%) energy=99
t=1418 A1 gather critical=power(16%) energy=99
t=1445 A0 gather critical=power(16%) energy=99
t=1469 A1 gather critical=power(16%) energy=99
t=1502 A0 gather critical=power(16%) energy=98
t=1520 A1 gather critical=power(16%) energy=98
t=1879 A0 noop critical=power(13%) energy=90
t=1917 A1 noop critical=power(13%) energy=93
t=1937 A0 process critical=power(13%) energy=99
t=1953 A1 process critical=power(13%) energy=99
t=1994 A0 deposit critical=power(13%) energy=100
t=2026 A1 deposit critical=power(13%) energy=100
t=2057 A0 process critical=power(12%) energy=100
t=2096 A1 process critical=power(12%) energy=100
t=2123 A0 deposit critical=power(12%) energy=100
t=2147 A0 process critical=power(12%) energy=100
t=2183 A1 deposit critical=power(12%) energy=100
t=2211 A0 deposit critical=power(11%) energy=100
t=2218 A1 process critical=power(11%) energy=100
t=2255 A0 process critical=power(11%) energy=100
t=2282 A1 deposit critical=power(11%) energy=100
t=2328 A1 process critical=power(11%) energy=100
t=2353 A0 deposit critical=power(11%) energy=100
t=2379 A1 deposit critical=power(10%) energy=100
t=2549 A0 gather critical=power(9%) energy=100
t=2576 A0 gather critical=power(9%) energy=100
t=2620 A1 gather critical=power(9%) energy=100
t=2632 A0 gather critical=power(9%) energy=99
t=2661 A1 gather critical=power(9%) energy=100
t=2700 A0 gather critical=power(8%) energy=99
t=2717 A1 gather critical=power(8%) energy=99
t=2743 A1 gather critical=power(8%) energy=99
t=2969 A0 noop critical=power(7%) energy=90
t=2994 A0 process critical=power(7%) energy=94
t=3011 A1 noop critical=power(6%) energy=91
t=3032 A1 process critical=power(6%) energy=94
t=3057 A0 deposit critical=power(6%) energy=100
t=3095 A0 process critical=power(9%) energy=100
t=3125 A1 deposit critical=power(9%) energy=100
t=3154 A0 deposit critical=power(12%) energy=100
t=3178 A1 process critical=power(14%) energy=100
t=3196 A0 process critical=power(14%) energy=100
t=3225 A1 deposit critical=power(14%) energy=100
t=3254 A1 process critical=biofilter(14%) energy=100
t=3276 A0 deposit critical=biofilter(14%) energy=100
t=3300 A0 process critical=biofilter(14%) energy=100
t=3318 A1 deposit critical=biofilter(14%) energy=100
t=3328 A1 process critical=biofilter(14%) energy=100
t=3353 A0 deposit critical=biofilter(14%) energy=100
t=3378 A1 deposit critical=biofilter(14%) energy=100
t=3636 A0 gather critical=biofilter(14%) energy=100
t=3656 A0 gather critical=biofilter(14%) energy=99
t=3675 A1 gather critical=biofilter(14%) energy=100
t=3705 A0 gather critical=biofilter(14%) energy=99
t=3740 A1 gather critical=biofilter(14%) energy=99
t=3759 A0 gather critical=biofilter(14%) energy=98
t=3802 A1 gather critical=biofilter(13%) energy=99
t=3846 A1 gather critical=biofilter(13%) energy=98
t=4188 A0 noop critical=biofilter(13%) energy=94
t=4204 A0 process critical=biofilter(13%) energy=96
t=4238 A1 noop critical=biofilter(13%) energy=92
t=4249 A0 deposit critical=biofilter(13%) energy=100
t=4282 A1 process critical=biofilter(15%) energy=98
t=4316 A0 process critical=biofilter(15%) energy=100
t=4340 A1 deposit critical=biofilter(15%) energy=100
t=4362 A1 process critical=biofilter(16%) energy=100
t=4388 A0 deposit critical=biofilter(16%) energy=100
t=4401 A0 process critical=biofilter(18%) energy=100
t=4414 A1 deposit critical=biofilter(18%) energy=100
t=4437 A1 process critical=biofilter(20%) energy=100
t=4464 A0 deposit critical=biofilter(20%) energy=100
t=4475 A0 process critical=power(21%) energy=100
t=4495 A1 deposit critical=power(21%) energy=100
t=4520 A1 process critical=power(21%) energy=100
t=4543 A0 deposit critical=power(21%) energy=100
t=4583 A1 deposit critical=power(21%) energy=100
t=4759 A0 gather critical=power(20%) energy=100
t=4785 A0 gather critical=power(20%) energy=100
t=4807 A1 gather critical=power(19%) energy=100
t=4853 A0 gather critical=power(19%) energy=99
t=4883 A1 gather critical=power(19%) energy=100
t=4884 A0 gather critical=power(19%) energy=99
t=4903 A1 gather critical=power(19%) energy=99
t=4927 A1 gather critical=power(19%) energy=99
t=5141 A0 noop critical=power(17%) energy=90
t=5173 A0 process critical=power(17%) energy=95
t=5191 A1 noop critical=power(17%) energy=90
t=5218 A1 process critical=power(17%) energy=94
t=5220 A0 deposit critical=power(17%) energy=100
t=5234 A0 process critical=power(20%) energy=100
t=5262 A1 deposit critical=power(20%) energy=100
t=5284 A1 process critical=power(23%) energy=100
t=5296 A0 deposit critical=power(22%) energy=100
t=5309 A0 process critical=power(25%) energy=100
t=5322 A1 deposit critical=power(25%) energy=100
t=5347 A1 process critical=biofilter(27%) energy=100
t=5360 A0 deposit critical=biofilter(27%) energy=100
t=5386 A0 process critical=biofilter(27%) energy=100
t=5404 A1 deposit critical=biofilter(27%) energy=100
t=5433 A1 process critical=biofilter(27%) energy=100
t=5449 A0 deposit critical=biofilter(27%) energy=100
t=5486 A1 deposit critical=biofilter(27%) energy=100
t=5738 A0 gather critical=biofilter(26%) energy=100
t=5758 A0 gather critical=biofilter(26%) energy=99
t=5774 A0 gather critical=biofilter(26%) energy=99
t=5784 A1 gather critical=biofilter(26%) energy=100
t=5801 A0 gather critical=biofilter(26%) energy=98
t=5819 A1 gather critical=biofilter(26%) energy=99
t=5905 A1 gather critical=biofilter(26%) energy=99
t=5940 A1 gather critical=biofilter(26%) energy=98
t=6259 A0 noop critical=biofilter(25%) energy=96
t=6291 A0 process critical=biofilter(25%) energy=100
t=6337 A1 noop critical=biofilter(25%) energy=92
t=6344 A0 deposit critical=biofilter(25%) energy=100
t=6386 A1 process critical=biofilter(27%) energy=100
t=6449 A0 process critical=biofilter(27%) energy=100
t=6462 A1 deposit critical=biofilter(27%) energy=100
t=6501 A1 process critical=biofilter(29%) energy=100
t=6527 A0 deposit critical=biofilter(29%) energy=100
t=6543 A0 process critical=biofilter(31%) energy=100
t=6581 A1 deposit critical=biofilter(31%) energy=100
t=6597 A0 deposit critical=power(32%) energy=100
t=6617 A1 process critical=power(32%) energy=100
t=6630 A0 process critical=power(32%) energy=100
t=6653 A1 deposit critical=power(32%) energy=100
t=6669 A1 process critical=power(32%) energy=100
t=6684 A0 deposit critical=power(32%) energy=100
t=6759 A1 deposit critical=power(31%) energy=100
t=6925 A0 gather critical=power(30%) energy=100
t=6949 A0 gather critical=power(30%) energy=100
t=6972 A1 gather critical=power(30%) energy=100
t=6990 A0 gather critical=power(30%) energy=99
t=7032 A1 gather critical=power(30%) energy=100
t=7061 A0 gather critical=power(30%) energy=99
t=7062 A1 gather critical=power(30%) energy=99
t=7103 A1 gather critical=power(29%) energy=99
t=7319 A0 noop critical=power(28%) energy=91
t=7352 A0 process critical=power(28%) energy=95
t=7379 A1 noop critical=power(28%) energy=93
t=7400 A1 process critical=power(27%) energy=96
t=7426 A0 deposit critical=power(27%) energy=100
t=7453 A0 process critical=thermal(30%) energy=100
t=7464 A1 deposit critical=thermal(30%) energy=100
t=7490 A1 process critical=thermal(30%) energy=100
t=7524 A0 deposit critical=thermal(30%) energy=100
t=7549 A1 deposit critical=thermal(30%) energy=100
t=7573 A0 process critical=thermal(30%) energy=100
t=7604 A1 process critical=thermal(29%) energy=100
t=7624 A0 deposit critical=thermal(29%) energy=100
t=7650 A0 process critical=thermal(29%) energy=100
t=7679 A1 deposit critical=thermal(29%) energy=100
t=7711 A1 process critical=thermal(29%) energy=100
t=7731 A0 deposit critical=thermal(29%) energy=100
t=7779 A1 deposit critical=thermal(29%) energy=100
t=7965 A0 gather critical=thermal(28%) energy=100
t=7992 A1 gather critical=thermal(28%) energy=100
t=8011 A0 gather critical=thermal(28%) energy=99
t=8039 A1 gather critical=thermal(28%) energy=99
t=8046 A0 gather critical=thermal(28%) energy=98
t=8087 A1 gather critical=thermal(28%) energy=98
t=8091 A0 gather critical=thermal(28%) energy=97
t=8121 A1 gather critical=thermal(28%) energy=97
t=8320 A0 noop critical=thermal(27%) energy=90
t=8350 A1 noop critical=thermal(27%) energy=93
t=8373 A0 process critical=thermal(27%) energy=98
t=8388 A1 process critical=thermal(27%) energy=98
t=8413 A0 deposit critical=thermal(26%) energy=100
t=8427 A0 process critical=thermal(28%) energy=100
t=8455 A1 deposit critical=thermal(28%) energy=100
t=8483 A1 process critical=thermal(30%) energy=100
t=8493 A0 deposit critical=thermal(30%) energy=100
t=8529 A0 process critical=thermal(31%) energy=100
t=8554 A1 deposit critical=thermal(31%) energy=100
t=8576 A1 process critical=thermal(32%) energy=100
t=8613 A0 deposit critical=thermal(32%) energy=100
t=8628 A1 deposit critical=thermal(33%) energy=100
t=8663 A0 process critical=thermal(34%) energy=100
t=8693 A1 process critical=thermal(33%) energy=100
t=8729 A0 deposit critical=thermal(33%) energy=100
t=8779 A1 deposit critical=power(33%) energy=100
t=8996 A0 gather critical=power(32%) energy=100
t=9025 A1 gather critical=power(32%) energy=100
t=9036 A0 gather critical=power(31%) energy=100
t=9062 A1 gather critical=power(31%) energy=100
t=9092 A0 gather critical=power(31%) energy=99
t=9119 A1 gather critical=power(31%) energy=99
t=9160 A0 gather critical=power(31%) energy=99
t=9194 A1 gather critical=power(30%) energy=99
t=9466 A0 noop critical=power(29%) energy=94
t=9475 A1 noop critical=power(29%) energy=92
t=9520 A0 process critical=power(28%) energy=100
t=9538 A1 process critical=power(28%) energy=100
t=9574 A0 deposit critical=power(28%) energy=100
t=9605 A1 deposit critical=power(31%) energy=100
t=9627 A0 process critical=power(32%) energy=100
t=9628 A1 process critical=power(32%) energy=100
t=9659 A0 deposit critical=power(32%) energy=100
t=9685 A1 deposit critical=thermal(32%) energy=100
t=9722 A0 process critical=thermal(32%) energy=100
t=9750 A1 process critical=thermal(31%) energy=100
t=9801 A0 deposit critical=thermal(31%) energy=100
t=9837 A1 deposit critical=thermal(31%) energy=100
t=9860 A0 process critical=thermal(31%) energy=100
t=9878 A1 process critical=thermal(31%) energy=100
t=9909 A0 deposit critical=thermal(31%) energy=100
t=9936 A1 deposit critical=thermal(31%) energy=100
t=10138 A0 gather critical=thermal(30%) energy=100
t=10166 A0 gather critical=thermal(30%) energy=99
t=10188 A1 gather critical=thermal(30%) energy=100
t=10211 A0 gather critical=thermal(30%) energy=98
t=10238 A1 gather critical=thermal(30%) energy=99
t=10245 A0 gather critical=thermal(30%) energy=97
t=10275 A1 gather critical=thermal(29%) energy=98
t=10320 A1 gather critical=thermal(29%) energy=97
t=10536 A0 noop critical=thermal(28%) energy=95
t=10590 A1 noop critical=thermal(28%) energy=96
t=10615 A0 process critical=thermal(28%) energy=100
t=10633 A1 process critical=thermal(28%) energy=100
t=10649 A0 deposit critical=thermal(28%) energy=100
t=10666 A0 process critical=thermal(30%) energy=100
t=10672 A1 deposit critical=thermal(30%) energy=100
t=10710 A1 process critical=thermal(31%) energy=100
t=10711 A0 deposit critical=thermal(31%) energy=100
t=10720 A0 process critical=power(31%) energy=100
t=10749 A1 deposit critical=power(31%) energy=100
t=10779 A1 process critical=power(31%) energy=100
t=10787 A0 deposit critical=power(31%) energy=100
t=10797 A0 process critical=power(31%) energy=100
t=10824 A1 deposit critical=power(30%) energy=100
t=10837 A1 process critical=power(30%) energy=100
t=10876 A0 deposit critical=power(30%) energy=100
t=10893 A1 deposit critical=power(30%) energy=100
t=11144 A0 gather critical=power(28%) energy=100
t=11162 A0 gather critical=power(28%) energy=100
t=11187 A1 gather critical=power(28%) energy=100
t=11204 A0 gather critical=power(28%) energy=99
t=11235 A1 gather critical=power(28%) energy=100
t=11250 A0 gather critical=power(28%) energy=99
t=11267 A1 gather critical=power(28%) energy=99
t=11323 A1 gather critical=power(27%) energy=99
t=11539 A0 noop critical=power(26%) energy=91
t=11546 A0 process critical=power(26%) energy=92
t=11615 A1 noop critical=power(26%) energy=95
t=11616 A0 deposit critical=power(26%) energy=100
t=11638 A1 process critical=power(28%) energy=98
t=11683 A0 process critical=power(28%) energy=100
t=11704 A1 deposit critical=power(28%) energy=100
t=11730 A1 process critical=power(29%) energy=100
t=11747 A0 deposit critical=power(29%) energy=100
t=11759 A0 process critical=power(31%) energy=100
t=11770 A1 deposit critical=power(31%) energy=100
t=11812 A1 process critical=power(31%) energy=100
t=11835 A0 deposit critical=power(31%) energy=100
t=11843 A0 process critical=biofilter(32%) energy=100
t=11852 A1 deposit critical=biofilter(32%) energy=100
t=11858 A1 process critical=biofilter(32%) energy=100
t=11907 A0 deposit critical=biofilter(31%) energy=100
t=11932 A1 deposit critical=biofilter(31%) energy=100
t=12243 A0 gather critical=biofilter(31%) energy=100
t=12269 A1 gather critical=biofilter(31%) energy=100
t=12303 A0 gather critical=biofilter(31%) energy=99
t=12315 A1 gather critical=biofilter(31%) energy=99
t=12343 A0 gather critical=thermal(31%) energy=99
t=12373 A1 gather critical=thermal(31%) energy=99
t=12382 A0 gather critical=thermal(31%) energy=98
t=12403 A1 gather critical=thermal(30%) energy=98
t=12773 A0 noop critical=thermal(29%) energy=90
t=12806 A0 process critical=thermal(29%) energy=95
t=12828 A1 noop critical=thermal(29%) energy=92
t=12848 A1 process critical=thermal(29%) energy=95
t=12866 A0 deposit critical=thermal(29%) energy=100
t=12887 A0 process critical=power(29%) energy=100
t=12913 A1 deposit critical=power(29%) energy=100
t=12942 A1 process critical=power(28%) energy=100
t=12973 A0 deposit critical=power(28%) energy=100
t=13020 A1 deposit critical=power(28%) energy=100
t=13054 A0 process critical=power(28%) energy=100
t=13106 A1 process critical=power(27%) energy=100
t=13146 A0 deposit critical=power(27%) energy=100
t=13173 A1 deposit critical=power(27%) energy=100
t=13204 A0 process critical=power(27%) energy=100
t=13266 A1 process critical=power(26%) energy=100
t=13304 A0 deposit critical=power(26%) energy=100
t=13337 A1 deposit critical=power(26%) energy=100
t=13548 A0 gather critical=power(25%) energy=100
t=13579 A0 gather critical=power(24%) energy=100
t=13611 A1 gather critical=power(24%) energy=100
t=13635 A0 gather critical=power(24%) energy=99
t=13664 A1 gather critical=power(24%) energy=100
t=13691 A0 gather critical=power(24%) energy=99
t=13722 A1 gather critical=power(24%) energy=99
t=13798 A1 gather critical=power(23%) energy=99
t=13994 A0 noop critical=power(22%) energy=91
t=14019 A0 process critical=power(22%) energy=95
t=14053 A0 deposit critical=power(22%) energy=99
t=14087 A1 noop critical=power(24%) energy=95
t=14109 A0 process critical=power(24%) energy=100
t=14128 A1 process critical=power(24%) energy=100
t=14140 A0 deposit critical=power(24%) energy=100
t=14157 A0 process critical=power(26%) energy=100
t=14200 A1 deposit critical=power(26%) energy=100
t=14205 A0 deposit critical=power(27%) energy=100
t=14233 A1 process critical=power(27%) energy=100
t=14262 A0 process critical=power(27%) energy=100
t=14283 A1 deposit critical=power(27%) energy=100
t=14325 A1 process critical=power(28%) energy=100
t=14347 A0 deposit critical=power(28%) energy=100
t=14413 A1 deposit critical=power(28%) energy=100
t=14446 A1 process critical=power(29%) energy=100
t=14485 A1 deposit critical=power(29%) energy=100
t=14595 A0 gather critical=power(29%) energy=100
t=14629 A0 gather critical=power(29%) energy=100
t=14662 A0 gather critical=power(29%) energy=99
t=14684 A1 gather critical=power(29%) energy=100
t=14718 A0 gather critical=power(28%) energy=99
t=14737 A1 gather critical=power(28%) energy=100
t=14801 A1 gather critical=power(28%) energy=99
t=14828 A1 gather critical=power(28%) energy=99
t=15017 A0 noop critical=power(27%) energy=93
t=15037 A0 process critical=power(27%) energy=96
t=15081 A0 deposit critical=power(26%) energy=100
t=15116 A1 noop critical=power(28%) energy=93
t=15140 A0 process critical=power(28%) energy=100
t=15158 A1 process critical=power(28%) energy=99
t=15183 A0 deposit critical=power(28%) energy=100
t=15203 A0 process critical=power(29%) energy=100
t=15236 A1 deposit critical=power(28%) energy=100
t=15263 A0 deposit critical=power(29%) energy=100
t=15305 A1 process critical=power(30%) energy=100
t=15307 A0 process critical=power(30%) energy=100
t=15346 A1 deposit critical=power(30%) energy=100
t=15370 A0 deposit critical=power(30%) energy=100
t=15382 A1 process critical=thermal(31%) energy=100
t=15440 A1 deposit critical=power(31%) energy=100
t=15454 A1 process critical=thermal(31%) energy=100
t=15497 A1 deposit critical=thermal(31%) energy=100
t=15577 A0 gather critical=thermal(31%) energy=100
t=15594 A0 gather critical=thermal(31%) energy=99
t=15645 A0 gather critical=thermal(30%) energy=98
t=15677 A1 gather critical=thermal(30%) energy=100
t=15701 A0 gather critical=thermal(30%) energy=97
t=15733 A1 gather critical=thermal(30%) energy=99
t=15796 A1 gather critical=thermal(30%) energy=98
t=15828 A1 gather critical=thermal(30%) energy=97
t=15967 A0 noop critical=thermal(29%) energy=90
t=15979 A0 process critical=thermal(29%) energy=92
t=16031 A0 deposit critical=thermal(29%) energy=99
t=16052 A0 process critical=power(29%) energy=100
t=16068 A1 noop critical=power(29%) energy=92
t=16092 A1 process critical=power(29%) energy=96
t=16108 A0 deposit critical=power(29%) energy=100
t=16116 A0 process critical=power(29%) energy=100
t=16137 A1 deposit critical=power(29%) energy=100
t=16182 A1 process critical=power(28%) energy=100
t=16194 A0 deposit critical=power(28%) energy=100
t=16218 A0 process critical=power(28%) energy=100
t=16231 A1 deposit critical=power(28%) energy=100
t=16255 A1 process critical=power(28%) energy=100
t=16270 A0 deposit critical=power(28%) energy=100
t=16315 A1 deposit critical=power(28%) energy=100
t=16341 A1 process critical=power(28%) energy=100
t=16377 A1 deposit critical=power(27%) energy=100
t=16516 A0 gather critical=power(26%) energy=100
t=16559 A0 gather critical=power(26%) energy=100
t=16590 A0 gather critical=power(26%) energy=99
t=16630 A1 gather critical=power(26%) energy=100
t=16662 A0 gather critical=power(26%) energy=99
t=16900 A1 noop critical=power(24%) energy=91
t=16914 A1 process critical=power(24%) energy=93
t=16937 A0 noop critical=power(24%) energy=92
t=16959 A0 process critical=power(24%) energy=95
t=16980 A1 deposit critical=power(24%) energy=100
t=17045 A0 deposit critical=power(24%) energy=100
t=17066 A0 process critical=power(27%) energy=100
t=17121 A0 deposit critical=power(27%) energy=100
t=17151 A0 process critical=power(28%) energy=100
t=17227 A1 gather critical=power(27%) energy=100
t=17264 A0 deposit critical=power(27%) energy=100
t=17282 A1 gather critical=power(28%) energy=100
t=17311 A0 process critical=power(28%) energy=100
t=17348 A1 gather critical=power(27%) energy=99
t=17370 A0 deposit critical=power(27%) energy=100
t=17393 A1 gather critical=power(28%) energy=99
t=17616 A0 gather critical=power(27%) energy=100
t=17643 A0 gather critical=power(27%) energy=100
t=17676 A1 noop critical=power(26%) energy=92
t=17696 A0 gather critical=power(26%) energy=99
t=17712 A1 process critical=power(26%) energy=97
t=17739 A0 gather critical=power(26%) energy=99
t=17761 A1 deposit critical=power(26%) energy=100
t=17829 A1 process critical=power(27%) energy=100
t=17867 A1 deposit critical=power(27%) energy=100
t=17892 A1 process critical=power(28%) energy=100
t=17938 A1 deposit critical=power(28%) energy=100
t=17950 A1 process critical=power(29%) energy=100
