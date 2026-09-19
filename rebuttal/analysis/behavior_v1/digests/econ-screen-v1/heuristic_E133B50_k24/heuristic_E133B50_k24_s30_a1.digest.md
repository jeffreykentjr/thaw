## H. HEADER
t=0-14416 unit_id=econ-screen-v1/heuristic_E133B50_k24/s30_a1 controller=heuristic condition=heuristic_E133B50_k24 config=econ_m133_b50_1x arm=k24 K=24 jitter_cv=0.5 seed=30
t=0-14416 outcome=loss survival=14416/18000 realized_gap=36.80 cv=1.08 dispatches=387 log_steps=333 deposits(bin)=99
t=0-14416 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-14416 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-14416 digest_version=1.1 est_tokens=6011 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=23 B=15 (OBS t=2026) I=100.0
t=3600 20% T=16 P=20 B=28 (OBS t=3506) I=100.0
t=5400 30% T=15 P=28 B=23 (OBS t=5508) I=100.0
t=7200 40% T=18 P=15 B=20 (OBS t=7032) I=100.0
t=9000 50% T=16 P=15 B=15 (OBS t=9025) I=100.0
t=10800 60% T=10 P=9 B=11 (OBS t=11005) I=100.0
t=12600 70% T=7 P=7 B=7 (OBS t=12514) I=100.0
t=14400 80% buffers n/a I=1.5
t=1727 power first <= 25% (controller critical= readout)
t=6066 thermal first <= 25% (controller critical= readout)
t=11459 power first <= 10% (controller critical= readout)
t=12303 biofilter first <= 25% (controller critical= readout)
t=13392 power first <= 0% (controller critical= readout)
t=13416 integrity first < 100 (99.90)
t=14416 integrity floor 0.00
t=14416 DEATH killing lane (last critical readout): power (0% at t=14157)

## T. TRIP/CYCLE TABLE
t=21-1087 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 280t in 4 spans
t=1087-2143 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 253t in 4 spans
t=2143-3408 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 257t in 4 spans
t=3408-4421 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 332t in 5 spans
t=4421-5469 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 287t in 5 spans
t=5469-6482 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 328t in 5 spans
t=6482-7081 A0.C7 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 125t in 2 spans
t=7081-8111 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 299t in 4 spans
t=8111-9082 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 329t in 5 spans
t=9082-10208 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 346t in 5 spans
t=10208-11255 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 291t in 5 spans
t=11255-12393 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 346t in 5 spans
t=12393-13870 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 344t in 5 spans
t=13870-14423 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-14416 A0 SUMMARY cycles=14 gathers/trip={2: 1, 4: 13} zone_lanes={'T': 22, 'P': 24, 'B/T': 8} mean_cycle=1029t idle=3817t (26.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 54, 'noop': 13, 'process': 50, 'deposit': 50}
t=35-1106 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 275t in 4 spans
t=1106-2203 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 313t in 5 spans
t=2203-3466 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 269t in 5 spans
t=3466-4457 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 304t in 4 spans
t=4457-5506 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 265t in 5 spans
t=5506-6357 A1.C6 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 273t in 4 spans
t=6357-6969 A1.C7 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 117t in 2 spans
t=6969-8031 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 297t in 3 spans
t=8031-9045 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 376t in 5 spans
t=9045-10107 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 339t in 4 spans
t=10107-11207 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 318t in 5 spans
t=11207-12335 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 338t in 3 spans
t=12335-13849 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 386t in 5 spans
t=13849-14423 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-14416 A1 SUMMARY cycles=14 gathers/trip={2: 1, 3: 1, 4: 12} zone_lanes={'T': 21, 'P': 24, 'B/T': 8} mean_cycle=1028t idle=3870t (26.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 53, 'noop': 13, 'process': 49, 'deposit': 49}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=13392 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 noop
t=13416-14416 E.3 integrity 100.0->0.0 (declining)
t=14423 E.4 end of metrics log outcome=loss
t=13468-14416 TERMINAL SEGMENT (last 15 logged steps):
t=13468 A0 process critical=power(0%) energy=100
t=13579 A1 deposit critical=power(0%) energy=100
t=13611 A0 deposit critical=power(0%) energy=100
t=13635 A1 process critical=power(0%) energy=100
t=13664 A0 process critical=power(0%) energy=100
t=13763 A1 deposit critical=power(0%) energy=100
t=13798 A0 deposit critical=power(0%) energy=100
t=14025 A1 gather critical=power(0%) energy=100
t=14047 A0 gather critical=power(0%) energy=100
t=14053 A1 gather critical=power(0%) energy=100
t=14087 A0 gather critical=power(0%) energy=100
t=14109 A1 gather critical=power(0%) energy=99
t=14128 A0 gather critical=power(0%) energy=99
t=14139 A1 gather critical=power(0%) energy=99
t=14157 A0 gather critical=power(0%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=40 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 10, 'deposit': 8} bin_action_starts=34 | per-agent A0:20 A1:20
t=1800-3600 log_steps=41 {'deposit': 16, 'process': 14, 'gather': 9, 'noop': 2} bin_action_starts=29 | per-agent A0:21 A1:20
t=3600-5400 log_steps=48 {'gather': 15, 'noop': 4, 'process': 15, 'deposit': 14} bin_action_starts=36 | per-agent A0:24 A1:24
t=5400-7200 log_steps=42 {'process': 12, 'deposit': 13, 'gather': 13, 'noop': 4} bin_action_starts=35 | per-agent A0:21 A1:21
t=7200-9000 log_steps=49 {'gather': 14, 'noop': 4, 'process': 16, 'deposit': 15} bin_action_starts=36 | per-agent A0:25 A1:24
t=9000-10800 log_steps=37 {'deposit': 9, 'gather': 16, 'noop': 3, 'process': 9} bin_action_starts=33 | per-agent A0:18 A1:19
t=10800-12600 log_steps=43 {'noop': 3, 'deposit': 16, 'process': 15, 'gather': 9} bin_action_starts=30 | per-agent A0:22 A1:21
t=12600-14400 log_steps=33 {'gather': 15, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=29 | per-agent A0:17 A1:16
t=14400-16200 log_steps=0 {} bin_action_starts=0 | per-agent 
t=0-14416 critical-lane priority flips per 1000 ticks: 0:2 1000:1 3000:1 4000:1 5000:1 6000:1 7000:1 9000:2 10000:1 12000:2
t=0-14416 gathers in a zone not serving the critical lane at dispatch: 8/107

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=15 A1 move_to critical=thermal(40%) energy=100
t=164 A0 gather critical=thermal(38%) energy=100
t=208 A1 gather critical=thermal(38%) energy=100
t=245 A0 gather critical=thermal(38%) energy=99
t=268 A1 gather critical=thermal(37%) energy=99
t=330 A0 gather critical=thermal(37%) energy=98
t=352 A1 gather critical=thermal(36%) energy=98
t=376 A0 gather critical=thermal(36%) energy=97
t=405 A1 gather critical=thermal(36%) energy=97
t=644 A0 noop critical=thermal(34%) energy=91
t=671 A0 process critical=thermal(33%) energy=95
t=685 A1 noop critical=thermal(33%) energy=91
t=691 A1 process critical=thermal(33%) energy=92
t=716 A0 deposit critical=thermal(33%) energy=100
t=724 A0 process critical=biofilter(37%) energy=100
t=728 A1 deposit critical=biofilter(37%) energy=97
t=763 A1 process critical=biofilter(36%) energy=100
t=796 A0 deposit critical=biofilter(36%) energy=100
t=812 A1 deposit critical=biofilter(36%) energy=100
t=857 A0 process critical=power(36%) energy=100
t=888 A1 process critical=power(35%) energy=100
t=906 A0 deposit critical=power(35%) energy=100
t=938 A0 process critical=power(35%) energy=100
t=966 A1 deposit critical=power(34%) energy=100
t=982 A1 process critical=power(34%) energy=100
t=1025 A0 deposit critical=power(33%) energy=100
t=1032 A1 deposit critical=power(33%) energy=100
t=1275 A0 gather critical=power(29%) energy=100
t=1325 A1 gather critical=power(28%) energy=100
t=1361 A0 gather critical=power(28%) energy=100
t=1398 A1 gather critical=power(27%) energy=100
t=1417 A0 gather critical=power(27%) energy=99
t=1418 A1 gather critical=power(27%) energy=99
t=1445 A0 gather critical=power(26%) energy=99
t=1469 A1 gather critical=power(26%) energy=99
t=1727 A0 noop critical=power(22%) energy=90
t=1750 A1 noop critical=power(21%) energy=91
t=1766 A0 process critical=power(21%) energy=96
t=1782 A1 process critical=power(21%) energy=96
t=1811 A0 deposit critical=power(20%) energy=100
t=1819 A0 process critical=power(26%) energy=100
t=1839 A1 deposit critical=power(26%) energy=100
t=1852 A1 process critical=biofilter(31%) energy=100
t=1857 A0 deposit critical=biofilter(31%) energy=100
t=1879 A0 process critical=biofilter(31%) energy=100
t=1917 A1 deposit critical=biofilter(31%) energy=100
t=1937 A0 deposit critical=biofilter(31%) energy=100
t=1953 A1 process critical=biofilter(31%) energy=100
t=1994 A0 process critical=biofilter(31%) energy=100
t=2026 A1 deposit critical=biofilter(31%) energy=100
t=2057 A0 deposit critical=biofilter(31%) energy=100
t=2096 A1 process critical=biofilter(30%) energy=100
t=2147 A1 deposit critical=biofilter(30%) energy=100
t=2401 A0 gather critical=biofilter(29%) energy=100
t=2447 A0 gather critical=biofilter(29%) energy=99
t=2487 A1 gather critical=biofilter(29%) energy=100
t=2529 A0 gather critical=biofilter(28%) energy=99
t=2549 A1 gather critical=biofilter(28%) energy=99
t=2576 A0 gather critical=biofilter(28%) energy=98
t=2620 A1 gather critical=biofilter(28%) energy=99
t=2661 A1 gather critical=biofilter(28%) energy=98
t=2994 A0 noop critical=biofilter(26%) energy=92
t=3011 A0 process critical=biofilter(26%) energy=95
t=3057 A1 noop critical=biofilter(26%) energy=92
t=3095 A0 deposit critical=biofilter(26%) energy=100
t=3125 A1 process critical=biofilter(30%) energy=100
t=3154 A0 process critical=biofilter(29%) energy=100
t=3178 A1 deposit critical=biofilter(29%) energy=100
t=3196 A1 process critical=biofilter(33%) energy=100
t=3225 A0 deposit critical=biofilter(33%) energy=100
t=3254 A0 process critical=thermal(35%) energy=100
t=3276 A1 deposit critical=thermal(35%) energy=100
t=3300 A1 process critical=thermal(35%) energy=100
t=3318 A0 deposit critical=thermal(35%) energy=100
t=3328 A0 process critical=thermal(35%) energy=100
t=3353 A1 deposit critical=thermal(34%) energy=100
t=3356 A1 process critical=thermal(34%) energy=100
t=3378 A0 deposit critical=thermal(34%) energy=100
t=3407 A1 deposit critical=thermal(34%) energy=100
t=3566 A0 gather critical=thermal(32%) energy=100
t=3600 A0 gather critical=thermal(32%) energy=99
t=3617 A1 gather critical=thermal(32%) energy=100
t=3636 A0 gather critical=thermal(32%) energy=98
t=3656 A1 gather critical=thermal(31%) energy=99
t=3675 A0 gather critical=thermal(31%) energy=97
t=3705 A1 gather critical=thermal(31%) energy=98
t=3759 A1 gather critical=thermal(30%) energy=97
t=3949 A0 noop critical=thermal(29%) energy=92
t=3978 A0 process critical=thermal(28%) energy=97
t=4002 A1 noop critical=thermal(28%) energy=91
t=4013 A1 process critical=thermal(28%) energy=93
t=4060 A0 deposit critical=thermal(27%) energy=100
t=4100 A1 deposit critical=power(31%) energy=100
t=4127 A0 process critical=power(30%) energy=100
t=4153 A1 process critical=power(30%) energy=100
t=4188 A0 deposit critical=power(29%) energy=100
t=4204 A1 deposit critical=power(29%) energy=100
t=4238 A0 process critical=power(28%) energy=100
t=4249 A1 process critical=power(28%) energy=100
t=4282 A0 deposit critical=power(28%) energy=100
t=4316 A1 deposit critical=power(27%) energy=100
t=4340 A0 process critical=power(27%) energy=100
t=4362 A1 process critical=power(26%) energy=100
t=4388 A0 deposit critical=power(26%) energy=100
t=4414 A1 deposit critical=power(26%) energy=100
t=4606 A0 gather critical=power(22%) energy=100
t=4643 A1 gather critical=power(22%) energy=100
t=4678 A0 gather critical=power(21%) energy=100
t=4699 A1 gather critical=power(21%) energy=100
t=4739 A0 gather critical=power(20%) energy=99
t=4759 A1 gather critical=power(20%) energy=99
t=4773 A0 gather critical=power(20%) energy=99
t=4785 A1 gather critical=power(20%) energy=99
t=5042 A0 noop critical=power(15%) energy=92
t=5072 A0 process critical=power(15%) energy=96
t=5101 A1 noop critical=power(14%) energy=93
t=5141 A1 process critical=power(14%) energy=99
t=5173 A0 deposit critical=power(13%) energy=100
t=5191 A1 deposit critical=power(19%) energy=100
t=5218 A0 process critical=power(24%) energy=100
t=5220 A1 process critical=power(24%) energy=100
t=5262 A0 deposit critical=power(24%) energy=100
t=5284 A1 deposit critical=power(29%) energy=100
t=5296 A0 process critical=thermal(33%) energy=100
t=5309 A1 process critical=thermal(33%) energy=100
t=5347 A0 deposit critical=thermal(33%) energy=100
t=5360 A1 deposit critical=thermal(32%) energy=100
t=5386 A0 process critical=thermal(32%) energy=100
t=5404 A1 process critical=thermal(32%) energy=100
t=5433 A0 deposit critical=thermal(32%) energy=100
t=5451 A1 deposit critical=thermal(31%) energy=100
t=5634 A0 gather critical=thermal(30%) energy=100
t=5667 A1 gather critical=thermal(29%) energy=100
t=5702 A0 gather critical=thermal(29%) energy=99
t=5738 A1 gather critical=thermal(29%) energy=99
t=5748 A0 gather critical=thermal(29%) energy=98
t=5758 A1 gather critical=thermal(28%) energy=98
t=5767 A0 gather critical=thermal(28%) energy=97
t=5974 A1 noop critical=thermal(26%) energy=92
t=6014 A0 noop critical=thermal(26%) energy=95
t=6022 A1 process critical=thermal(26%) energy=99
t=6046 A0 process critical=thermal(26%) energy=100
t=6066 A1 deposit critical=thermal(25%) energy=100
t=6104 A1 process critical=thermal(27%) energy=100
t=6131 A0 deposit critical=thermal(27%) energy=100
t=6162 A0 process critical=thermal(28%) energy=100
t=6191 A1 deposit critical=thermal(28%) energy=100
t=6214 A1 process critical=thermal(30%) energy=100
t=6259 A0 deposit critical=thermal(29%) energy=100
t=6291 A1 deposit critical=thermal(31%) energy=100
t=6295 A0 process critical=thermal(33%) energy=100
t=6344 A0 deposit critical=thermal(33%) energy=100
t=6386 A0 process critical=thermal(34%) energy=100
t=6449 A0 deposit critical=thermal(34%) energy=100
t=6501 A1 gather critical=thermal(35%) energy=100
t=6527 A1 gather critical=thermal(35%) energy=99
t=6630 A0 gather critical=thermal(34%) energy=100
t=6653 A0 gather critical=thermal(33%) energy=99
t=6759 A1 noop critical=thermal(32%) energy=95
t=6772 A1 process critical=thermal(32%) energy=97
t=6814 A1 deposit critical=thermal(32%) energy=100
t=6830 A1 process critical=thermal(34%) energy=100
t=6855 A0 noop critical=thermal(33%) energy=91
t=6876 A0 process critical=power(33%) energy=94
t=6912 A1 deposit critical=power(33%) energy=100
t=6925 A0 deposit critical=power(32%) energy=100
t=6972 A0 process critical=power(32%) energy=100
t=7032 A0 deposit critical=power(31%) energy=100
t=7158 A1 gather critical=power(29%) energy=100
t=7174 A1 gather critical=power(28%) energy=100
t=7218 A1 gather critical=power(28%) energy=99
t=7248 A1 gather critical=power(27%) energy=99
t=7282 A0 gather critical=power(27%) energy=100
t=7319 A0 gather critical=power(26%) energy=100
t=7352 A0 gather critical=power(25%) energy=99
t=7379 A0 gather critical=power(25%) energy=99
t=7549 A1 noop critical=power(22%) energy=93
t=7573 A1 process critical=power(22%) energy=96
t=7604 A1 deposit critical=power(21%) energy=100
t=7624 A1 process critical=power(27%) energy=100
t=7650 A0 noop critical=power(27%) energy=94
t=7679 A0 process critical=power(26%) energy=98
t=7711 A1 deposit critical=power(26%) energy=100
t=7731 A0 deposit critical=thermal(31%) energy=100
t=7767 A1 process critical=thermal(30%) energy=100
t=7779 A0 process critical=thermal(30%) energy=100
t=7817 A1 deposit critical=thermal(30%) energy=100
t=7837 A0 deposit critical=thermal(30%) energy=100
t=7873 A1 process critical=thermal(29%) energy=100
t=7919 A0 process critical=thermal(29%) energy=100
t=7965 A1 deposit critical=thermal(28%) energy=100
t=7992 A0 deposit critical=thermal(28%) energy=100
t=8039 A0 process critical=thermal(28%) energy=100
t=8087 A0 deposit critical=thermal(27%) energy=100
t=8173 A1 gather critical=thermal(26%) energy=100
t=8190 A1 gather critical=thermal(26%) energy=99
t=8233 A1 gather critical=thermal(26%) energy=98
t=8270 A0 gather critical=thermal(25%) energy=100
t=8296 A1 gather critical=thermal(25%) energy=97
t=8306 A0 gather critical=thermal(25%) energy=99
t=8350 A0 gather critical=thermal(25%) energy=98
t=8373 A0 gather critical=thermal(24%) energy=97
t=8529 A1 noop critical=thermal(23%) energy=92
t=8554 A1 process critical=thermal(22%) energy=96
t=8613 A0 noop critical=thermal(22%) energy=91
t=8628 A1 deposit critical=thermal(22%) energy=100
t=8663 A0 process critical=thermal(23%) energy=98
t=8693 A1 process critical=thermal(23%) energy=100
t=8729 A0 deposit critical=thermal(23%) energy=100
t=8779 A1 deposit critical=thermal(24%) energy=100
t=8798 A0 process critical=thermal(26%) energy=100
t=8826 A1 process critical=thermal(26%) energy=100
t=8860 A0 deposit critical=thermal(25%) energy=100
t=8888 A1 deposit critical=thermal(27%) energy=100
t=8919 A0 process critical=thermal(29%) energy=100
t=8955 A1 process critical=thermal(28%) energy=100
t=8962 A0 deposit critical=thermal(28%) energy=100
t=8983 A0 process critical=thermal(30%) energy=100
t=8996 A1 deposit critical=thermal(30%) energy=100
t=9036 A0 deposit critical=power(30%) energy=100
t=9217 A1 gather critical=power(27%) energy=100
t=9236 A1 gather critical=power(27%) energy=100
t=9266 A0 gather critical=power(26%) energy=100
t=9318 A1 gather critical=power(25%) energy=99
t=9342 A0 gather critical=power(25%) energy=100
t=9364 A1 gather critical=power(24%) energy=99
t=9365 A0 gather critical=power(24%) energy=99
t=9421 A0 gather critical=power(24%) energy=99
t=9627 A1 noop critical=power(20%) energy=91
t=9628 A1 process critical=power(20%) energy=91
t=9659 A1 deposit critical=power(20%) energy=95
t=9685 A1 process critical=power(25%) energy=99
t=9722 A0 noop critical=power(25%) energy=95
t=9750 A1 deposit critical=power(24%) energy=100
t=9801 A0 process critical=power(25%) energy=100
t=9837 A1 process critical=power(25%) energy=100
t=9860 A0 deposit critical=power(24%) energy=100
t=9878 A0 process critical=thermal(25%) energy=100
t=9909 A1 deposit critical=thermal(25%) energy=100
t=9936 A0 deposit critical=thermal(25%) energy=100
t=9963 A1 process critical=thermal(24%) energy=100
t=10011 A0 process critical=thermal(24%) energy=100
t=10051 A1 deposit critical=thermal(23%) energy=100
t=10072 A0 deposit critical=thermal(23%) energy=100
t=10115 A0 process critical=thermal(23%) energy=100
t=10166 A0 deposit critical=thermal(22%) energy=100
t=10275 A1 gather critical=thermal(21%) energy=100
t=10309 A1 gather critical=thermal(21%) energy=99
t=10357 A0 gather critical=thermal(20%) energy=100
t=10384 A1 gather critical=thermal(20%) energy=98
t=10424 A0 gather critical=thermal(20%) energy=99
t=10441 A1 gather critical=thermal(20%) energy=97
t=10488 A0 gather critical=thermal(19%) energy=98
t=10590 A0 gather critical=thermal(18%) energy=97
t=10749 A1 noop critical=thermal(17%) energy=93
t=10779 A1 process critical=thermal(16%) energy=97
t=10824 A0 noop critical=thermal(16%) energy=92
t=10837 A1 deposit critical=thermal(16%) energy=100
t=10876 A0 process critical=thermal(17%) energy=100
t=10893 A1 process critical=thermal(17%) energy=100
t=10935 A0 deposit critical=thermal(17%) energy=100
t=10975 A1 deposit critical=power(18%) energy=100
t=10987 A0 process critical=power(18%) energy=100
t=11005 A1 process critical=power(18%) energy=100
t=11029 A0 deposit critical=power(17%) energy=100
t=11046 A0 process critical=power(17%) energy=100
t=11061 A1 deposit critical=power(17%) energy=100
t=11091 A1 process critical=power(16%) energy=100
t=11144 A0 deposit critical=power(15%) energy=100
t=11157 A1 deposit critical=power(15%) energy=100
t=11162 A0 process critical=power(15%) energy=100
t=11204 A0 deposit critical=power(14%) energy=100
t=11387 A1 gather critical=power(11%) energy=100
t=11410 A1 gather critical=power(11%) energy=100
t=11427 A0 gather critical=power(11%) energy=100
t=11459 A1 gather critical=power(10%) energy=99
t=11497 A0 gather critical=power(9%) energy=100
t=11531 A1 gather critical=power(9%) energy=99
t=11539 A0 gather critical=power(9%) energy=99
t=11615 A0 gather critical=power(8%) energy=99
t=11812 A1 noop critical=power(4%) energy=93
t=11835 A1 process critical=power(4%) energy=97
t=11907 A0 noop critical=power(3%) energy=97
t=11932 A1 deposit critical=power(2%) energy=100
t=11956 A0 process critical=power(8%) energy=100
t=11962 A1 process critical=power(8%) energy=100
t=11991 A0 deposit critical=power(7%) energy=100
t=12019 A0 process critical=power(9%) energy=100
t=12071 A1 deposit critical=power(8%) energy=100
t=12125 A0 deposit critical=power(11%) energy=100
t=12153 A1 process critical=power(13%) energy=100
t=12167 A0 process critical=power(12%) energy=100
t=12192 A1 deposit critical=power(12%) energy=100
t=12205 A1 process critical=power(14%) energy=100
t=12243 A0 deposit critical=power(13%) energy=100
t=12269 A1 deposit critical=power(15%) energy=100
t=12303 A0 process critical=biofilter(15%) energy=100
t=12343 A0 deposit critical=biofilter(15%) energy=100
t=12586 A1 gather critical=power(14%) energy=100
t=12618 A1 gather critical=power(13%) energy=99
t=12641 A1 gather critical=power(13%) energy=99
t=12671 A0 gather critical=power(12%) energy=100
t=12713 A1 gather critical=power(12%) energy=98
t=12727 A0 gather critical=power(11%) energy=99
t=12773 A0 gather critical=power(11%) energy=99
t=12806 A0 gather critical=power(10%) energy=98
t=13146 A1 noop critical=power(4%) energy=95
t=13173 A1 process critical=power(4%) energy=99
t=13204 A0 noop critical=power(3%) energy=94
t=13266 A1 deposit critical=power(2%) energy=100
t=13304 A0 process critical=power(2%) energy=100
t=13337 A1 process critical=power(1%) energy=100
t=13357 A0 deposit critical=power(1%) energy=100
t=13392 A0 process critical=power(0%) energy=100
t=13423 A1 deposit critical=power(0%) energy=100
t=13432 A0 deposit critical=power(0%) energy=100
t=13458 A1 process critical=power(0%) energy=100
t=13468 A0 process critical=power(0%) energy=100
t=13579 A1 deposit critical=power(0%) energy=100
t=13611 A0 deposit critical=power(0%) energy=100
t=13635 A1 process critical=power(0%) energy=100
t=13664 A0 process critical=power(0%) energy=100
t=13763 A1 deposit critical=power(0%) energy=100
t=13798 A0 deposit critical=power(0%) energy=100
t=14025 A1 gather critical=power(0%) energy=100
t=14047 A0 gather critical=power(0%) energy=100
t=14053 A1 gather critical=power(0%) energy=100
t=14087 A0 gather critical=power(0%) energy=100
t=14109 A1 gather critical=power(0%) energy=99
t=14128 A0 gather critical=power(0%) energy=99
t=14139 A1 gather critical=power(0%) energy=99
t=14157 A0 gather critical=power(0%) energy=99
