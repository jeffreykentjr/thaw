## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k24/s30_a1 controller=heuristic condition=heuristic_L1_k24 config=level1_1x arm=k24 K=24 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=35.24 cv=1.06 dispatches=511 log_steps=442 deposits(bin)=132
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=7496 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=24 B=17 (OBS t=2026) I=100.0
t=3600 20% T=21 P=21 B=30 (OBS t=3506) I=100.0
t=5400 30% T=22 P=29 B=27 (OBS t=5508) I=100.0
t=7200 40% T=24 P=20 B=24 (OBS t=7032) I=100.0
t=9000 50% T=24 P=17 B=20 (OBS t=9025) I=100.0
t=10800 60% T=38 P=13 B=19 (OBS t=11005) I=100.0
t=12600 70% T=32 P=18 B=16 (OBS t=12514) I=100.0
t=14400 80% T=31 P=9 B=25 (OBS t=14529) I=100.0
t=16200 90% T=25 P=9 B=22 (OBS t=16031) I=100.0
t=18000 100% T=18 P=8 B=19 (OBS t=18011) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=724 biofilter first <= 25% (controller critical= readout)
t=812 power first <= 25% (controller critical= readout)
t=5042 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1087 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 280t in 4 spans
t=1087-2143 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 253t in 4 spans
t=2143-3408 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 257t in 4 spans
t=3408-4421 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 332t in 5 spans
t=4421-5469 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 287t in 5 spans
t=5469-6482 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 328t in 5 spans
t=6482-7399 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 227t in 5 spans
t=7399-8265 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 230t in 4 spans
t=8265-9558 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 356t in 5 spans
t=9558-10635 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 357t in 5 spans
t=10635-11636 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 292t in 5 spans
t=11636-12606 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 274t in 4 spans
t=12606-13849 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 286t in 5 spans
t=13849-14757 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 192t in 3 spans
t=14757-15626 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 179t in 4 spans
t=15626-16721 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 266t in 4 spans
t=16721-17696 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 147t in 3 spans
t=17696-18000 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'T': 16, 'P': 44, 'B/T': 12} mean_cycle=999t idle=4543t (25.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 72, 'noop': 17, 'process': 68, 'deposit': 68}
t=35-1106 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 275t in 4 spans
t=1106-2203 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 313t in 5 spans
t=2203-3466 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 269t in 5 spans
t=3466-4457 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 304t in 4 spans
t=4457-5506 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 265t in 5 spans
t=5506-6357 A1.C6 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 273t in 4 spans
t=6357-7268 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 203t in 4 spans
t=7268-8157 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 218t in 3 spans
t=8157-9454 A1.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 318t in 4 spans
t=9454-10508 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 296t in 4 spans
t=10508-11551 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 320t in 5 spans
t=11551-12550 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 285t in 5 spans
t=12550-13711 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 257t in 4 spans
t=13711-14695 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 322t in 5 spans
t=14695-15223 A1.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 33t in 1 spans
t=15223-16214 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 228t in 4 spans
t=16214-17368 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 291t in 4 spans
t=17368-18000 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x1 | idle 37t in 1 spans
t=0-18000 A1 SUMMARY cycles=18 gathers/trip={1: 1, 3: 1, 4: 16} zone_lanes={'T': 15, 'P': 41, 'B/T': 12} mean_cycle=998t idle=4507t (25.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 68, 'noop': 18, 'process': 65, 'deposit': 64}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17586-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17586 A1 gather critical=power(10%) energy=100
t=17616 A0 deposit critical=power(10%) energy=100
t=17643 A1 gather critical=power(11%) energy=99
t=17696 A1 gather critical=power(11%) energy=99
t=17867 A0 gather critical=power(9%) energy=100
t=17892 A0 gather critical=power(9%) energy=100
t=17911 A0 gather critical=power(9%) energy=99
t=17938 A1 noop critical=power(9%) energy=90
t=17950 A0 gather critical=power(8%) energy=99
t=17975 A1 process critical=power(8%) energy=96

## C. CONTROLLER TURN USE
t=0-1800 log_steps=40 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 10, 'deposit': 8} bin_action_starts=34 | per-agent A0:20 A1:20
t=1800-3600 log_steps=41 {'deposit': 16, 'process': 14, 'gather': 9, 'noop': 2} bin_action_starts=29 | per-agent A0:21 A1:20
t=3600-5400 log_steps=48 {'gather': 15, 'noop': 4, 'process': 15, 'deposit': 14} bin_action_starts=36 | per-agent A0:24 A1:24
t=5400-7200 log_steps=48 {'process': 15, 'deposit': 14, 'gather': 15, 'noop': 4} bin_action_starts=38 | per-agent A0:24 A1:24
t=7200-9000 log_steps=40 {'deposit': 11, 'process': 10, 'gather': 16, 'noop': 3} bin_action_starts=34 | per-agent A0:20 A1:20
t=9000-10800 log_steps=46 {'deposit': 16, 'noop': 3, 'process': 15, 'gather': 12} bin_action_starts=33 | per-agent A0:22 A1:24
t=10800-12600 log_steps=48 {'gather': 12, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=36 | per-agent A0:26 A1:22
t=12600-14400 log_steps=39 {'gather': 16, 'noop': 4, 'process': 10, 'deposit': 9} bin_action_starts=32 | per-agent A0:18 A1:21
t=14400-16200 log_steps=47 {'deposit': 16, 'process': 15, 'gather': 13, 'noop': 3} bin_action_starts=37 | per-agent A0:25 A1:22
t=16200-18000 log_steps=45 {'noop': 4, 'process': 13, 'deposit': 12, 'gather': 16} bin_action_starts=35 | per-agent A0:26 A1:19
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 3000:2 5000:1 6000:1 7000:1 8000:2 12000:4
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 17/140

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
t=812 A1 deposit critical=power(19%) energy=100
t=857 A0 process critical=power(18%) energy=100
t=888 A1 process critical=power(18%) energy=100
t=906 A0 deposit critical=power(18%) energy=100
t=938 A0 process critical=power(18%) energy=100
t=966 A1 deposit critical=power(17%) energy=100
t=982 A1 process critical=power(17%) energy=100
t=1025 A0 deposit critical=power(17%) energy=100
t=1032 A1 deposit critical=power(17%) energy=100
t=1275 A0 gather critical=power(15%) energy=100
t=1325 A1 gather critical=power(14%) energy=100
t=1361 A0 gather critical=power(14%) energy=100
t=1398 A1 gather critical=power(14%) energy=100
t=1417 A0 gather critical=power(14%) energy=99
t=1418 A1 gather critical=power(14%) energy=99
t=1445 A0 gather critical=power(13%) energy=99
t=1469 A1 gather critical=power(13%) energy=99
t=1727 A0 noop critical=power(11%) energy=90
t=1750 A1 noop critical=power(11%) energy=91
t=1766 A0 process critical=power(11%) energy=96
t=1782 A1 process critical=power(11%) energy=96
t=1811 A0 deposit critical=power(11%) energy=100
t=1819 A0 process critical=power(13%) energy=100
t=1839 A1 deposit critical=power(13%) energy=100
t=1852 A1 process critical=power(16%) energy=100
t=1857 A0 deposit critical=power(16%) energy=100
t=1879 A0 process critical=biofilter(17%) energy=100
t=1917 A1 deposit critical=biofilter(17%) energy=100
t=1937 A0 deposit critical=biofilter(17%) energy=100
t=1953 A1 process critical=biofilter(17%) energy=100
t=1994 A0 process critical=biofilter(17%) energy=100
t=2026 A1 deposit critical=biofilter(17%) energy=100
t=2057 A0 deposit critical=biofilter(16%) energy=100
t=2096 A1 process critical=biofilter(16%) energy=100
t=2147 A1 deposit critical=biofilter(16%) energy=100
t=2401 A0 gather critical=biofilter(16%) energy=100
t=2447 A0 gather critical=biofilter(16%) energy=99
t=2487 A1 gather critical=biofilter(16%) energy=100
t=2529 A0 gather critical=biofilter(16%) energy=99
t=2549 A1 gather critical=biofilter(16%) energy=99
t=2576 A0 gather critical=biofilter(16%) energy=98
t=2620 A1 gather critical=biofilter(15%) energy=99
t=2661 A1 gather critical=biofilter(15%) energy=98
t=2994 A0 noop critical=biofilter(15%) energy=92
t=3011 A0 process critical=biofilter(15%) energy=95
t=3057 A1 noop critical=biofilter(15%) energy=92
t=3095 A0 deposit critical=biofilter(15%) energy=100
t=3125 A1 process critical=biofilter(17%) energy=100
t=3154 A0 process critical=biofilter(17%) energy=100
t=3178 A1 deposit critical=biofilter(17%) energy=100
t=3196 A1 process critical=biofilter(18%) energy=100
t=3225 A0 deposit critical=biofilter(18%) energy=100
t=3254 A0 process critical=biofilter(20%) energy=100
t=3276 A1 deposit critical=biofilter(20%) energy=100
t=3300 A1 process critical=thermal(22%) energy=100
t=3318 A0 deposit critical=thermal(22%) energy=100
t=3328 A0 process critical=thermal(22%) energy=100
t=3353 A1 deposit critical=thermal(21%) energy=100
t=3356 A1 process critical=thermal(21%) energy=100
t=3378 A0 deposit critical=thermal(21%) energy=100
t=3407 A1 deposit critical=thermal(21%) energy=100
t=3566 A0 gather critical=power(20%) energy=100
t=3600 A0 gather critical=power(20%) energy=99
t=3617 A1 gather critical=power(20%) energy=100
t=3636 A0 gather critical=power(20%) energy=98
t=3656 A1 gather critical=power(20%) energy=99
t=3675 A0 gather critical=power(20%) energy=97
t=3705 A1 gather critical=power(19%) energy=98
t=3759 A1 gather critical=power(19%) energy=97
t=3949 A0 noop critical=power(17%) energy=92
t=3978 A0 process critical=power(17%) energy=97
t=4002 A1 noop critical=power(17%) energy=91
t=4013 A1 process critical=power(17%) energy=93
t=4060 A0 deposit critical=power(17%) energy=100
t=4100 A1 deposit critical=power(16%) energy=100
t=4127 A0 process critical=power(16%) energy=100
t=4153 A1 process critical=power(16%) energy=100
t=4188 A0 deposit critical=power(16%) energy=100
t=4204 A1 deposit critical=power(15%) energy=100
t=4238 A0 process critical=power(15%) energy=100
t=4249 A1 process critical=power(15%) energy=100
t=4282 A0 deposit critical=power(15%) energy=100
t=4316 A1 deposit critical=power(14%) energy=100
t=4340 A0 process critical=power(14%) energy=100
t=4362 A1 process critical=power(14%) energy=100
t=4388 A0 deposit critical=power(14%) energy=100
t=4414 A1 deposit critical=power(14%) energy=100
t=4606 A0 gather critical=power(12%) energy=100
t=4643 A1 gather critical=power(12%) energy=100
t=4678 A0 gather critical=power(12%) energy=100
t=4699 A1 gather critical=power(11%) energy=100
t=4739 A0 gather critical=power(11%) energy=99
t=4759 A1 gather critical=power(11%) energy=99
t=4773 A0 gather critical=power(11%) energy=99
t=4785 A1 gather critical=power(11%) energy=99
t=5042 A0 noop critical=power(9%) energy=92
t=5072 A0 process critical=power(8%) energy=96
t=5101 A1 noop critical=power(8%) energy=93
t=5141 A1 process critical=power(8%) energy=99
t=5173 A0 deposit critical=power(8%) energy=100
t=5191 A1 deposit critical=power(10%) energy=100
t=5218 A0 process critical=power(13%) energy=100
t=5220 A1 process critical=power(13%) energy=100
t=5262 A0 deposit critical=power(13%) energy=100
t=5284 A1 deposit critical=power(16%) energy=100
t=5296 A0 process critical=power(19%) energy=100
t=5309 A1 process critical=power(19%) energy=100
t=5347 A0 deposit critical=power(18%) energy=100
t=5360 A1 deposit critical=power(21%) energy=100
t=5386 A0 process critical=thermal(23%) energy=100
t=5404 A1 process critical=thermal(23%) energy=100
t=5433 A0 deposit critical=thermal(23%) energy=100
t=5451 A1 deposit critical=thermal(23%) energy=100
t=5634 A0 gather critical=thermal(22%) energy=100
t=5667 A1 gather critical=thermal(22%) energy=100
t=5702 A0 gather critical=thermal(22%) energy=99
t=5738 A1 gather critical=thermal(21%) energy=99
t=5748 A0 gather critical=thermal(21%) energy=98
t=5758 A1 gather critical=thermal(21%) energy=98
t=5767 A0 gather critical=thermal(21%) energy=97
t=5974 A1 noop critical=thermal(21%) energy=92
t=6014 A0 noop critical=thermal(20%) energy=95
t=6022 A1 process critical=thermal(20%) energy=99
t=6046 A0 process critical=thermal(20%) energy=100
t=6066 A1 deposit critical=thermal(20%) energy=100
t=6104 A1 process critical=thermal(21%) energy=100
t=6131 A0 deposit critical=thermal(21%) energy=100
t=6162 A0 process critical=thermal(22%) energy=100
t=6191 A1 deposit critical=thermal(22%) energy=100
t=6214 A1 process critical=thermal(23%) energy=100
t=6259 A0 deposit critical=thermal(23%) energy=100
t=6291 A1 deposit critical=power(23%) energy=100
t=6295 A0 process critical=power(23%) energy=100
t=6344 A0 deposit critical=power(22%) energy=100
t=6386 A0 process critical=power(22%) energy=100
t=6449 A0 deposit critical=power(21%) energy=100
t=6543 A1 gather critical=power(21%) energy=100
t=6581 A1 gather critical=power(20%) energy=100
t=6597 A1 gather critical=power(20%) energy=99
t=6617 A1 gather critical=power(20%) energy=99
t=6653 A0 gather critical=power(20%) energy=100
t=6684 A0 gather critical=power(20%) energy=100
t=6724 A0 gather critical=power(19%) energy=99
t=6759 A0 gather critical=power(19%) energy=99
t=6912 A1 noop critical=power(18%) energy=93
t=6925 A1 process critical=power(18%) energy=95
t=6972 A1 deposit critical=power(17%) energy=100
t=6990 A1 process critical=power(20%) energy=100
t=7032 A0 noop critical=power(20%) energy=92
t=7061 A1 deposit critical=power(20%) energy=100
t=7062 A0 process critical=power(23%) energy=97
t=7091 A1 process critical=power(22%) energy=100
t=7103 A0 deposit critical=power(22%) energy=100
t=7117 A0 process critical=power(23%) energy=100
t=7136 A1 deposit critical=power(23%) energy=100
t=7158 A1 process critical=thermal(23%) energy=100
t=7174 A0 deposit critical=thermal(23%) energy=100
t=7189 A0 process critical=thermal(23%) energy=100
t=7218 A1 deposit critical=thermal(23%) energy=100
t=7282 A0 deposit critical=thermal(23%) energy=100
t=7306 A0 process critical=thermal(23%) energy=100
t=7352 A0 deposit critical=thermal(22%) energy=100
t=7426 A1 gather critical=thermal(22%) energy=100
t=7453 A1 gather critical=thermal(22%) energy=99
t=7490 A1 gather critical=thermal(22%) energy=98
t=7524 A1 gather critical=thermal(22%) energy=97
t=7549 A0 gather critical=thermal(22%) energy=100
t=7604 A0 gather critical=thermal(21%) energy=99
t=7624 A0 gather critical=thermal(21%) energy=98
t=7650 A0 gather critical=thermal(21%) energy=97
t=7767 A1 noop critical=thermal(21%) energy=90
t=7779 A1 process critical=thermal(21%) energy=92
t=7817 A1 deposit critical=thermal(21%) energy=97
t=7837 A1 process critical=thermal(22%) energy=100
t=7873 A0 noop critical=thermal(21%) energy=90
t=7919 A1 deposit critical=thermal(21%) energy=100
t=7965 A0 process critical=thermal(22%) energy=100
t=7992 A1 process critical=thermal(22%) energy=100
t=8011 A0 deposit critical=thermal(22%) energy=100
t=8039 A0 process critical=biofilter(22%) energy=100
t=8046 A1 deposit critical=biofilter(22%) energy=100
t=8087 A1 process critical=biofilter(22%) energy=100
t=8091 A0 deposit critical=biofilter(22%) energy=100
t=8121 A0 process critical=biofilter(22%) energy=100
t=8125 A1 deposit critical=biofilter(22%) energy=100
t=8165 A0 deposit critical=biofilter(22%) energy=100
t=8173 A0 process critical=biofilter(22%) energy=100
t=8233 A0 deposit critical=biofilter(22%) energy=100
t=8413 A1 gather critical=biofilter(21%) energy=100
t=8455 A1 gather critical=power(21%) energy=99
t=8483 A1 gather critical=power(21%) energy=99
t=8529 A0 gather critical=power(21%) energy=100
t=8554 A1 gather critical=power(21%) energy=98
t=8576 A0 gather critical=power(20%) energy=99
t=8628 A0 gather critical=power(20%) energy=99
t=8663 A0 gather critical=power(20%) energy=98
t=8983 A1 noop critical=power(17%) energy=93
t=8996 A1 process critical=power(17%) energy=95
t=9036 A1 deposit critical=power(17%) energy=100
t=9062 A0 noop critical=power(17%) energy=93
t=9092 A1 process critical=power(16%) energy=100
t=9119 A0 process critical=power(16%) energy=100
t=9160 A1 deposit critical=power(16%) energy=100
t=9194 A0 deposit critical=power(15%) energy=100
t=9217 A1 process critical=power(15%) energy=100
t=9236 A0 process critical=power(15%) energy=100
t=9266 A1 deposit critical=power(15%) energy=100
t=9318 A0 deposit critical=power(14%) energy=100
t=9342 A1 process critical=power(14%) energy=100
t=9364 A0 process critical=power(14%) energy=100
t=9399 A1 deposit critical=power(14%) energy=100
t=9421 A0 deposit critical=power(14%) energy=100
t=9466 A0 process critical=power(13%) energy=100
t=9520 A0 deposit critical=power(13%) energy=100
t=9627 A1 gather critical=power(12%) energy=100
t=9656 A1 gather critical=power(12%) energy=100
t=9685 A1 gather critical=power(12%) energy=99
t=9722 A1 gather critical=power(11%) energy=99
t=9750 A0 gather critical=power(11%) energy=100
t=9837 A0 gather critical=power(10%) energy=100
t=9860 A0 gather critical=power(10%) energy=99
t=9878 A0 gather critical=power(10%) energy=99
t=10051 A1 noop critical=power(9%) energy=94
t=10072 A1 process critical=power(8%) energy=97
t=10115 A1 deposit critical=power(8%) energy=100
t=10138 A0 noop critical=power(11%) energy=91
t=10166 A1 process critical=power(11%) energy=100
t=10188 A0 process critical=power(11%) energy=98
t=10211 A1 deposit critical=power(10%) energy=100
t=10238 A1 process critical=power(13%) energy=100
t=10245 A0 deposit critical=power(13%) energy=100
t=10275 A0 process critical=power(14%) energy=100
t=10309 A1 deposit critical=power(14%) energy=100
t=10320 A0 deposit critical=power(14%) energy=100
t=10357 A1 process critical=power(15%) energy=100
t=10384 A0 process critical=power(15%) energy=100
t=10424 A1 deposit critical=power(15%) energy=100
t=10441 A0 deposit critical=power(16%) energy=100
t=10536 A0 process critical=power(16%) energy=100
t=10590 A0 deposit critical=power(15%) energy=100
t=10710 A1 gather critical=power(15%) energy=100
t=10749 A1 gather critical=power(15%) energy=100
t=10779 A1 gather critical=power(15%) energy=99
t=10797 A1 gather critical=power(15%) energy=99
t=10824 A0 gather critical=power(14%) energy=100
t=10876 A0 gather critical=power(14%) energy=100
t=10893 A0 gather critical=power(14%) energy=99
t=10935 A0 gather critical=power(14%) energy=99
t=11091 A1 noop critical=power(12%) energy=94
t=11144 A1 process critical=power(12%) energy=100
t=11187 A1 deposit critical=power(12%) energy=100
t=11204 A0 noop critical=power(13%) energy=91
t=11235 A1 process critical=power(13%) energy=100
t=11250 A0 process critical=power(13%) energy=97
t=11267 A1 deposit critical=power(13%) energy=100
t=11308 A1 process critical=power(14%) energy=100
t=11323 A0 deposit critical=power(13%) energy=100
t=11358 A0 process critical=power(14%) energy=100
t=11362 A1 deposit critical=power(14%) energy=100
t=11387 A1 process critical=power(15%) energy=100
t=11410 A0 deposit critical=power(15%) energy=100
t=11427 A0 process critical=power(16%) energy=100
t=11459 A1 deposit critical=power(15%) energy=100
t=11497 A0 deposit critical=power(16%) energy=100
t=11539 A0 process critical=power(17%) energy=100
t=11615 A0 deposit critical=power(16%) energy=100
t=11730 A1 gather critical=power(16%) energy=100
t=11747 A1 gather critical=power(16%) energy=100
t=11770 A1 gather critical=power(16%) energy=99
t=11812 A0 gather critical=power(16%) energy=100
t=11835 A1 gather critical=power(15%) energy=99
t=11843 A0 gather critical=power(15%) energy=100
t=11907 A0 gather critical=power(15%) energy=99
t=11932 A0 gather critical=power(15%) energy=99
t=12125 A1 noop critical=power(13%) energy=97
t=12153 A1 process critical=power(13%) energy=100
t=12181 A0 noop critical=power(13%) energy=90
t=12192 A0 process critical=power(13%) energy=92
t=12205 A1 deposit critical=power(12%) energy=100
t=12243 A1 process critical=power(14%) energy=100
t=12269 A0 deposit critical=power(14%) energy=100
t=12303 A0 process critical=power(15%) energy=100
t=12315 A1 deposit critical=power(15%) energy=100
t=12343 A1 process critical=power(15%) energy=100
t=12373 A0 deposit critical=power(15%) energy=100
t=12382 A1 deposit critical=power(16%) energy=100
t=12403 A0 process critical=biofilter(17%) energy=100
t=12424 A1 process critical=biofilter(17%) energy=100
t=12468 A0 deposit critical=power(16%) energy=100
t=12489 A1 deposit critical=biofilter(16%) energy=100
t=12514 A0 process critical=biofilter(16%) energy=100
t=12564 A0 deposit critical=biofilter(16%) energy=100
t=12806 A1 gather critical=biofilter(16%) energy=100
t=12828 A1 gather critical=biofilter(16%) energy=99
t=12848 A1 gather critical=biofilter(16%) energy=99
t=12866 A0 gather critical=biofilter(16%) energy=100
t=12887 A1 gather critical=biofilter(16%) energy=98
t=12913 A0 gather critical=biofilter(16%) energy=99
t=12973 A0 gather critical=power(15%) energy=99
t=13020 A0 gather critical=power(15%) energy=98
t=13304 A1 noop critical=power(13%) energy=92
t=13337 A1 process critical=power(12%) energy=97
t=13392 A1 deposit critical=power(12%) energy=100
t=13423 A0 noop critical=power(12%) energy=93
t=13432 A1 process critical=power(12%) energy=100
t=13458 A0 process critical=power(11%) energy=98
t=13468 A1 deposit critical=power(11%) energy=100
t=13472 A1 process critical=power(11%) energy=100
t=13502 A0 deposit critical=power(11%) energy=100
t=13527 A1 deposit critical=power(11%) energy=100
t=13548 A0 process critical=power(11%) energy=100
t=13579 A1 process critical=power(10%) energy=100
t=13611 A0 deposit critical=power(10%) energy=100
t=13635 A1 deposit critical=power(10%) energy=100
t=13664 A0 process critical=power(10%) energy=100
t=13722 A0 deposit critical=power(9%) energy=100
t=13763 A0 process critical=power(9%) energy=100
t=13798 A0 deposit critical=power(9%) energy=100
t=13884 A1 gather critical=power(8%) energy=100
t=13907 A1 gather critical=power(8%) energy=100
t=13925 A1 gather critical=power(8%) energy=99
t=13963 A1 gather critical=power(7%) energy=99
t=14025 A0 gather critical=power(7%) energy=100
t=14047 A0 gather critical=power(7%) energy=100
t=14087 A0 gather critical=power(6%) energy=99
t=14109 A0 gather critical=power(6%) energy=99
t=14233 A1 noop critical=power(5%) energy=92
t=14262 A1 process critical=power(5%) energy=96
t=14325 A1 deposit critical=power(4%) energy=100
t=14347 A1 process critical=power(7%) energy=100
t=14385 A0 noop critical=power(7%) energy=95
t=14413 A1 deposit critical=power(7%) energy=100
t=14446 A0 process critical=power(9%) energy=100
t=14457 A1 process critical=power(8%) energy=100
t=14485 A0 deposit critical=power(8%) energy=100
t=14493 A0 process critical=power(9%) energy=100
t=14529 A1 deposit critical=power(9%) energy=100
t=14574 A0 deposit critical=power(9%) energy=100
t=14595 A1 process critical=power(10%) energy=100
t=14599 A0 process critical=power(10%) energy=100
t=14629 A1 deposit critical=power(10%) energy=100
t=14662 A0 deposit critical=power(11%) energy=100
t=14684 A0 process critical=power(12%) energy=100
t=14718 A0 deposit critical=power(11%) energy=100
t=14874 A1 gather critical=power(11%) energy=100
t=14938 A0 gather critical=power(11%) energy=100
t=14965 A0 gather critical=power(10%) energy=100
t=15017 A0 gather critical=power(10%) energy=99
t=15037 A0 gather critical=power(10%) energy=99
t=15116 A1 noop critical=power(9%) energy=91
t=15140 A1 process critical=power(9%) energy=95
t=15183 A1 deposit critical=power(9%) energy=100
t=15305 A0 noop critical=power(10%) energy=93
t=15307 A0 process critical=power(10%) energy=94
t=15346 A0 deposit critical=power(9%) energy=99
t=15370 A0 process critical=power(10%) energy=100
t=15404 A1 gather critical=power(10%) energy=100
t=15440 A0 deposit critical=power(10%) energy=100
t=15454 A1 gather critical=power(10%) energy=100
t=15461 A0 process critical=power(10%) energy=100
t=15497 A1 gather critical=power(10%) energy=99
t=15500 A0 deposit critical=power(10%) energy=100
t=15527 A0 process critical=power(11%) energy=100
t=15542 A1 gather critical=power(11%) energy=99
t=15577 A0 deposit critical=power(10%) energy=100
t=15828 A1 noop critical=power(9%) energy=91
t=15859 A0 gather critical=power(9%) energy=100
t=15884 A1 process critical=power(9%) energy=100
t=15908 A0 gather critical=power(9%) energy=100
t=15941 A1 deposit critical=power(9%) energy=100
t=15967 A0 gather critical=power(9%) energy=99
t=15979 A1 process critical=power(9%) energy=100
t=15995 A0 gather critical=power(9%) energy=99
t=16031 A1 deposit critical=power(9%) energy=100
t=16068 A1 process critical=power(10%) energy=100
t=16108 A1 deposit critical=power(9%) energy=100
t=16116 A1 process critical=power(10%) energy=100
t=16182 A1 deposit critical=power(10%) energy=100
t=16292 A0 noop critical=power(10%) energy=92
t=16315 A0 process critical=power(10%) energy=96
t=16377 A0 deposit critical=power(9%) energy=100
t=16411 A0 process critical=power(10%) energy=100
t=16451 A1 gather critical=power(9%) energy=100
t=16452 A0 deposit critical=power(9%) energy=100
t=16474 A0 process critical=power(10%) energy=100
t=16516 A1 gather critical=power(10%) energy=100
t=16559 A0 deposit critical=power(10%) energy=100
t=16574 A1 gather critical=power(10%) energy=99
t=16590 A0 process critical=power(10%) energy=100
t=16630 A1 gather critical=power(10%) energy=99
t=16662 A0 deposit critical=power(10%) energy=100
t=16900 A0 gather critical=power(9%) energy=100
t=16914 A1 noop critical=power(9%) energy=92
t=16937 A1 process critical=power(9%) energy=95
t=16959 A0 gather critical=power(8%) energy=100
t=16980 A1 deposit critical=power(8%) energy=100
t=17017 A0 gather critical=power(9%) energy=99
t=17045 A1 process critical=power(9%) energy=100
t=17066 A0 gather critical=power(9%) energy=99
t=17093 A1 deposit critical=power(8%) energy=100
t=17151 A1 process critical=power(9%) energy=100
t=17227 A1 deposit critical=power(8%) energy=100
t=17264 A1 process critical=power(9%) energy=100
t=17311 A1 deposit critical=power(9%) energy=100
t=17370 A0 noop critical=power(9%) energy=94
t=17393 A0 process critical=power(9%) energy=97
t=17437 A0 deposit critical=power(9%) energy=100
t=17459 A0 process critical=power(9%) energy=100
t=17507 A0 deposit critical=power(9%) energy=100
t=17526 A0 process critical=power(10%) energy=100
t=17552 A1 gather critical=power(10%) energy=100
t=17560 A0 deposit critical=power(10%) energy=100
t=17572 A0 process critical=power(11%) energy=100
t=17586 A1 gather critical=power(10%) energy=100
t=17616 A0 deposit critical=power(10%) energy=100
t=17643 A1 gather critical=power(11%) energy=99
t=17696 A1 gather critical=power(11%) energy=99
t=17867 A0 gather critical=power(9%) energy=100
t=17892 A0 gather critical=power(9%) energy=100
t=17911 A0 gather critical=power(9%) energy=99
t=17938 A1 noop critical=power(9%) energy=90
t=17950 A0 gather critical=power(8%) energy=99
t=17975 A1 process critical=power(8%) energy=96
