## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k16/s30_a1 controller=heuristic condition=heuristic_L0_k16 config=level0_1x arm=k16 K=16 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=30.17 cv=1.54 dispatches=597 log_steps=519 deposits(bin)=157
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8685 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=48 P=13 B=19 (OBS t=2000) I=100.0
t=3600 20% T=42 P=27 B=16 (OBS t=3506) I=100.0
t=5400 30% T=34 P=39 B=29 (OBS t=5508) I=100.0
t=7200 40% T=39 P=30 B=42 (OBS t=7000) I=100.0
t=9000 50% T=39 P=38 B=38 (OBS t=9017) I=100.0
t=10800 60% T=56 P=38 B=35 (OBS t=11002) I=100.0
t=12600 70% T=50 P=30 B=46 (OBS t=12515) I=100.0
t=14400 80% T=43 P=42 B=43 (OBS t=14516) I=100.0
t=16200 90% T=43 P=41 B=40 (OBS t=16011) I=100.0
t=18000 100% T=43 P=42 B=47 (OBS t=18001) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=605 biofilter first <= 25% (controller critical= readout)
t=1146 power first <= 25% (controller critical= readout)
t=2450 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-859 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 176t in 4 spans
t=859-1925 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 184t in 4 spans
t=1925-2770 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 159t in 4 spans
t=2770-3845 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 176t in 4 spans
t=3845-4710 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 131t in 4 spans
t=4710-5773 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 100t in 3 spans
t=5773-6562 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 175t in 4 spans
t=6562-7345 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 108t in 2 spans
t=7345-8194 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 224t in 4 spans
t=8194-9147 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 211t in 4 spans
t=9147-10194 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 149t in 4 spans
t=10194-11007 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 131t in 3 spans
t=11007-12085 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 184t in 5 spans
t=12085-12821 A0.C14 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 74t in 2 spans
t=12821-13698 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 208t in 3 spans
t=13698-14518 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 170t in 4 spans
t=14518-15353 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 98t in 2 spans
t=15353-16361 A0.C18 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 122t in 3 spans
t=16361-17189 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 160t in 4 spans
t=17189-18000 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x3 | idle 112t in 3 spans
t=0-18000 A0 SUMMARY cycles=20 gathers/trip={3: 1, 4: 19} zone_lanes={'T': 12, 'B/T': 24, 'P': 43} mean_cycle=899t idle=3052t (17.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 79, 'noop': 20, 'process': 79, 'deposit': 78}
t=31-905 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 171t in 4 spans
t=905-1930 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 121t in 3 spans
t=1930-2810 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 184t in 4 spans
t=2810-3859 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 145t in 4 spans
t=3859-4730 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 132t in 4 spans
t=4730-5817 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 181t in 5 spans
t=5817-6601 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 175t in 4 spans
t=6601-7423 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 117t in 3 spans
t=7423-8233 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 172t in 3 spans
t=8233-9186 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 165t in 4 spans
t=9186-10240 A1.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 127t in 3 spans
t=10240-11050 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 91t in 2 spans
t=11050-12109 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 190t in 5 spans
t=12109-12989 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 185t in 5 spans
t=12989-13847 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 216t in 5 spans
t=13847-14666 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 127t in 3 spans
t=14666-15448 A1.C17 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 160t in 4 spans
t=15448-16442 A1.C18 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 65t in 2 spans
t=16442-17283 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 136t in 4 spans
t=17283-18000 A1.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x3 | idle 74t in 2 spans
t=0-18000 A1 SUMMARY cycles=20 gathers/trip={4: 20} zone_lanes={'T': 20, 'B/T': 24, 'P': 36} mean_cycle=898t idle=2934t (16.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 80, 'noop': 22, 'process': 80, 'deposit': 79}

## E. EVENT LOG
t=0 E.1 warn: 11 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17825-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17825 A1 deposit critical=thermal(39%) energy=100
t=17846 A1 process critical=thermal(41%) energy=100
t=17852 A0 deposit critical=thermal(41%) energy=100
t=17869 A0 process critical=thermal(41%) energy=100
t=17891 A1 deposit critical=thermal(41%) energy=100
t=17915 A1 process critical=thermal(42%) energy=100
t=17933 A0 deposit critical=power(42%) energy=100
t=17934 A0 process critical=thermal(42%) energy=100
t=17955 A1 deposit critical=thermal(42%) energy=100
t=17980 A1 process critical=power(42%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=46 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 13, 'deposit': 11} bin_action_starts=37 | per-agent A0:24 A1:22
t=1800-3600 log_steps=47 {'deposit': 14, 'process': 13, 'gather': 16, 'noop': 4} bin_action_starts=37 | per-agent A0:23 A1:24
t=3600-5400 log_steps=47 {'process': 14, 'deposit': 15, 'gather': 16, 'noop': 2} bin_action_starts=38 | per-agent A0:23 A1:24
t=5400-7200 log_steps=62 {'noop': 6, 'process': 20, 'deposit': 20, 'gather': 16} bin_action_starts=44 | per-agent A0:33 A1:29
t=7200-9000 log_steps=54 {'process': 17, 'deposit': 16, 'gather': 16, 'noop': 5} bin_action_starts=41 | per-agent A0:25 A1:29
t=9000-10800 log_steps=46 {'process': 13, 'deposit': 13, 'gather': 16, 'noop': 4} bin_action_starts=37 | per-agent A0:23 A1:23
t=10800-12600 log_steps=46 {'process': 14, 'deposit': 15, 'gather': 15, 'noop': 2} bin_action_starts=37 | per-agent A0:22 A1:24
t=12600-14400 log_steps=57 {'noop': 6, 'process': 18, 'deposit': 17, 'gather': 16} bin_action_starts=42 | per-agent A0:30 A1:27
t=14400-16200 log_steps=52 {'deposit': 16, 'process': 16, 'gather': 16, 'noop': 4} bin_action_starts=40 | per-agent A0:25 A1:27
t=16200-18000 log_steps=62 {'process': 21, 'deposit': 20, 'gather': 16, 'noop': 5} bin_action_starts=45 | per-agent A0:29 A1:33
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:1 5000:1 6000:1 7000:2 9000:3 10000:1 11000:1 14000:1 15000:1 16000:1 17000:4
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 15/159

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=11 A1 move_to critical=thermal(20%) energy=100
t=165 A0 gather critical=thermal(19%) energy=100
t=180 A1 gather critical=thermal(19%) energy=100
t=221 A0 gather critical=thermal(19%) energy=99
t=236 A1 gather critical=thermal(19%) energy=99
t=252 A0 gather critical=thermal(19%) energy=98
t=271 A1 gather critical=thermal(19%) energy=98
t=295 A0 gather critical=thermal(19%) energy=97
t=324 A1 gather critical=thermal(19%) energy=97
t=532 A0 noop critical=thermal(18%) energy=92
t=543 A0 process critical=thermal(18%) energy=93
t=573 A1 noop critical=thermal(18%) energy=93
t=593 A0 deposit critical=thermal(18%) energy=100
t=605 A1 process critical=biofilter(19%) energy=98
t=626 A0 process critical=biofilter(19%) energy=100
t=645 A1 deposit critical=biofilter(19%) energy=100
t=656 A1 process critical=biofilter(19%) energy=100
t=685 A0 deposit critical=biofilter(19%) energy=100
t=690 A0 process critical=biofilter(19%) energy=100
t=713 A1 deposit critical=biofilter(19%) energy=100
t=726 A1 process critical=biofilter(19%) energy=100
t=751 A0 deposit critical=biofilter(19%) energy=100
t=771 A0 process critical=biofilter(19%) energy=100
t=798 A1 deposit critical=biofilter(19%) energy=100
t=799 A1 process critical=biofilter(19%) energy=100
t=814 A0 deposit critical=biofilter(19%) energy=100
t=852 A1 deposit critical=biofilter(19%) energy=100
t=1126 A0 gather critical=biofilter(18%) energy=100
t=1146 A0 gather critical=power(18%) energy=99
t=1169 A1 gather critical=power(18%) energy=100
t=1179 A0 gather critical=power(18%) energy=99
t=1189 A1 gather critical=power(18%) energy=99
t=1208 A0 gather critical=power(18%) energy=98
t=1213 A1 gather critical=power(18%) energy=99
t=1235 A1 gather critical=power(17%) energy=98
t=1586 A0 noop critical=power(15%) energy=91
t=1601 A0 process critical=power(15%) energy=94
t=1632 A1 noop critical=power(15%) energy=94
t=1658 A0 deposit critical=power(15%) energy=100
t=1686 A1 process critical=power(15%) energy=100
t=1700 A0 process critical=power(15%) energy=100
t=1718 A1 deposit critical=power(14%) energy=100
t=1747 A1 process critical=power(14%) energy=100
t=1755 A0 deposit critical=power(14%) energy=100
t=1775 A0 process critical=power(14%) energy=100
t=1801 A1 deposit critical=power(14%) energy=100
t=1813 A1 process critical=power(14%) energy=100
t=1830 A0 deposit critical=power(14%) energy=100
t=1831 A0 process critical=power(14%) energy=100
t=1857 A1 deposit critical=power(14%) energy=100
t=1863 A1 process critical=power(14%) energy=100
t=1888 A0 deposit critical=power(13%) energy=100
t=1907 A1 deposit critical=power(13%) energy=100
t=2105 A0 gather critical=power(12%) energy=100
t=2121 A1 gather critical=power(12%) energy=100
t=2133 A0 gather critical=power(12%) energy=100
t=2153 A1 gather critical=power(12%) energy=100
t=2172 A0 gather critical=power(12%) energy=99
t=2186 A1 gather critical=power(12%) energy=99
t=2202 A0 gather critical=power(11%) energy=99
t=2214 A1 gather critical=power(11%) energy=99
t=2450 A0 noop critical=power(10%) energy=91
t=2470 A1 noop critical=power(10%) energy=91
t=2493 A0 process critical=power(10%) energy=97
t=2506 A1 process critical=power(10%) energy=97
t=2534 A0 deposit critical=power(9%) energy=100
t=2544 A0 process critical=power(12%) energy=100
t=2563 A1 deposit critical=power(12%) energy=100
t=2585 A1 process critical=power(15%) energy=100
t=2587 A0 deposit critical=power(15%) energy=100
t=2604 A0 process critical=biofilter(18%) energy=100
t=2616 A1 deposit critical=biofilter(17%) energy=100
t=2631 A1 process critical=biofilter(17%) energy=100
t=2651 A0 deposit critical=biofilter(17%) energy=100
t=2667 A0 process critical=biofilter(17%) energy=100
t=2674 A1 deposit critical=biofilter(17%) energy=100
t=2706 A1 process critical=biofilter(17%) energy=100
t=2732 A0 deposit critical=biofilter(17%) energy=100
t=2767 A1 deposit critical=biofilter(17%) energy=100
t=3027 A0 gather critical=biofilter(17%) energy=100
t=3053 A0 gather critical=biofilter(17%) energy=99
t=3069 A1 gather critical=biofilter(17%) energy=100
t=3094 A0 gather critical=biofilter(17%) energy=99
t=3117 A1 gather critical=biofilter(17%) energy=99
t=3131 A0 gather critical=biofilter(17%) energy=98
t=3158 A1 gather critical=biofilter(17%) energy=99
t=3180 A1 gather critical=biofilter(17%) energy=98
t=3521 A0 noop critical=biofilter(16%) energy=91
t=3529 A0 process critical=biofilter(16%) energy=92
t=3562 A1 noop critical=biofilter(16%) energy=92
t=3571 A0 deposit critical=biofilter(16%) energy=97
t=3589 A1 process critical=biofilter(18%) energy=96
t=3601 A0 process critical=biofilter(18%) energy=100
t=3620 A1 deposit critical=biofilter(18%) energy=100
t=3631 A1 process critical=biofilter(20%) energy=100
t=3632 A0 deposit critical=biofilter(20%) energy=100
t=3656 A0 process critical=biofilter(22%) energy=100
t=3671 A1 deposit critical=biofilter(22%) energy=100
t=3688 A1 process critical=biofilter(24%) energy=100
t=3710 A0 deposit critical=biofilter(24%) energy=100
t=3738 A0 process critical=biofilter(26%) energy=100
t=3756 A1 deposit critical=biofilter(26%) energy=100
t=3778 A1 process critical=power(26%) energy=100
t=3801 A0 deposit critical=power(26%) energy=100
t=3832 A1 deposit critical=power(25%) energy=100
t=4030 A0 gather critical=power(24%) energy=100
t=4044 A1 gather critical=power(24%) energy=100
t=4070 A0 gather critical=power(24%) energy=100
t=4088 A1 gather critical=power(24%) energy=100
t=4109 A0 gather critical=power(24%) energy=99
t=4128 A1 gather critical=power(24%) energy=99
t=4144 A0 gather critical=power(24%) energy=99
t=4174 A1 gather critical=power(23%) energy=99
t=4422 A0 noop critical=power(22%) energy=90
t=4437 A1 noop critical=power(22%) energy=92
t=4448 A0 process critical=power(22%) energy=94
t=4458 A1 process critical=power(22%) energy=95
t=4485 A0 deposit critical=power(21%) energy=99
t=4508 A0 process critical=power(24%) energy=100
t=4516 A1 deposit critical=power(24%) energy=100
t=4529 A1 process critical=power(27%) energy=100
t=4544 A0 deposit critical=power(27%) energy=100
t=4555 A0 process critical=power(30%) energy=100
t=4572 A1 deposit critical=power(30%) energy=100
t=4586 A1 process critical=biofilter(30%) energy=100
t=4610 A0 deposit critical=biofilter(30%) energy=100
t=4619 A0 process critical=biofilter(30%) energy=100
t=4635 A1 deposit critical=biofilter(30%) energy=100
t=4650 A1 process critical=biofilter(30%) energy=100
t=4662 A0 deposit critical=biofilter(30%) energy=100
t=4709 A1 deposit critical=biofilter(30%) energy=100
t=4969 A0 gather critical=biofilter(29%) energy=100
t=4993 A1 gather critical=biofilter(29%) energy=100
t=5016 A0 gather critical=biofilter(29%) energy=99
t=5033 A1 gather critical=biofilter(29%) energy=99
t=5049 A0 gather critical=biofilter(29%) energy=99
t=5070 A1 gather critical=biofilter(29%) energy=99
t=5083 A0 gather critical=biofilter(29%) energy=98
t=5101 A1 gather critical=biofilter(29%) energy=98
t=5488 A0 noop critical=biofilter(29%) energy=93
t=5496 A1 noop critical=biofilter(29%) energy=91
t=5513 A0 process critical=biofilter(28%) energy=97
t=5530 A1 process critical=biofilter(28%) energy=96
t=5547 A0 deposit critical=biofilter(28%) energy=100
t=5567 A0 process critical=biofilter(30%) energy=100
t=5582 A1 deposit critical=biofilter(30%) energy=100
t=5592 A1 process critical=biofilter(32%) energy=100
t=5609 A0 deposit critical=biofilter(32%) energy=100
t=5618 A0 process critical=thermal(34%) energy=100
t=5637 A1 deposit critical=thermal(34%) energy=100
t=5656 A1 process critical=thermal(34%) energy=100
t=5663 A0 deposit critical=thermal(34%) energy=100
t=5687 A0 process critical=thermal(34%) energy=100
t=5704 A1 deposit critical=thermal(34%) energy=100
t=5719 A1 process critical=thermal(34%) energy=100
t=5743 A0 deposit critical=thermal(33%) energy=100
t=5777 A1 deposit critical=thermal(33%) energy=100
t=5928 A0 gather critical=thermal(33%) energy=100
t=5949 A0 gather critical=thermal(33%) energy=99
t=5973 A1 gather critical=thermal(33%) energy=100
t=5977 A0 gather critical=thermal(33%) energy=98
t=5991 A1 gather critical=thermal(33%) energy=99
t=6000 A0 gather critical=thermal(33%) energy=97
t=6019 A1 gather critical=thermal(32%) energy=98
t=6044 A1 gather critical=thermal(32%) energy=97
t=6232 A0 noop critical=thermal(32%) energy=92
t=6247 A0 process critical=thermal(32%) energy=94
t=6271 A1 noop critical=thermal(31%) energy=92
t=6286 A1 process critical=thermal(31%) energy=94
t=6295 A0 deposit critical=thermal(31%) energy=100
t=6317 A0 process critical=thermal(33%) energy=100
t=6323 A1 deposit critical=thermal(33%) energy=99
t=6353 A1 process critical=power(34%) energy=100
t=6365 A0 deposit critical=power(34%) energy=100
t=6389 A0 process critical=power(34%) energy=100
t=6410 A1 deposit critical=power(34%) energy=100
t=6425 A1 process critical=power(33%) energy=100
t=6426 A0 deposit critical=power(33%) energy=100
t=6445 A0 process critical=power(33%) energy=100
t=6464 A1 deposit critical=power(33%) energy=100
t=6489 A1 process critical=power(33%) energy=100
t=6508 A0 deposit critical=power(33%) energy=100
t=6566 A1 deposit critical=power(33%) energy=100
t=6733 A0 gather critical=power(32%) energy=100
t=6752 A0 gather critical=power(31%) energy=100
t=6785 A0 gather critical=power(31%) energy=99
t=6799 A1 gather critical=power(31%) energy=100
t=6814 A0 gather critical=power(31%) energy=99
t=6832 A1 gather critical=power(31%) energy=100
t=6857 A1 gather critical=power(31%) energy=99
t=6880 A1 gather critical=power(31%) energy=99
t=7068 A0 noop critical=power(30%) energy=91
t=7085 A0 process critical=power(29%) energy=93
t=7119 A0 deposit critical=power(29%) energy=98
t=7123 A0 process critical=power(32%) energy=99
t=7148 A1 noop critical=power(32%) energy=92
t=7149 A1 process critical=power(32%) energy=92
t=7155 A0 deposit critical=power(32%) energy=100
t=7157 A0 process critical=power(35%) energy=100
t=7194 A1 deposit critical=power(35%) energy=98
t=7199 A0 deposit critical=power(36%) energy=100
t=7206 A1 process critical=thermal(38%) energy=100
t=7224 A0 process critical=thermal(38%) energy=100
t=7259 A1 deposit critical=thermal(38%) energy=100
t=7270 A0 deposit critical=thermal(38%) energy=100
t=7298 A1 process critical=thermal(38%) energy=100
t=7333 A1 deposit critical=thermal(38%) energy=100
t=7345 A1 process critical=thermal(37%) energy=100
t=7383 A1 deposit critical=thermal(37%) energy=100
t=7498 A0 gather critical=thermal(37%) energy=100
t=7520 A0 gather critical=thermal(37%) energy=99
t=7547 A0 gather critical=thermal(37%) energy=98
t=7581 A1 gather critical=thermal(37%) energy=100
t=7584 A0 gather critical=thermal(37%) energy=97
t=7601 A1 gather critical=thermal(36%) energy=99
t=7627 A1 gather critical=thermal(36%) energy=98
t=7648 A1 gather critical=thermal(36%) energy=97
t=7812 A0 noop critical=thermal(36%) energy=90
t=7830 A0 process critical=thermal(36%) energy=93
t=7884 A1 noop critical=thermal(35%) energy=93
t=7899 A0 deposit critical=thermal(35%) energy=100
t=7905 A1 process critical=thermal(36%) energy=96
t=7911 A0 process critical=thermal(36%) energy=100
t=7948 A1 deposit critical=thermal(36%) energy=100
t=7964 A0 deposit critical=thermal(37%) energy=100
t=7980 A1 process critical=power(38%) energy=100
t=7984 A0 process critical=power(38%) energy=100
t=8023 A1 deposit critical=power(38%) energy=100
t=8058 A0 deposit critical=power(37%) energy=100
t=8094 A1 process critical=power(37%) energy=100
t=8113 A0 process critical=power(37%) energy=100
t=8133 A1 deposit critical=power(37%) energy=100
t=8140 A1 process critical=power(37%) energy=100
t=8149 A0 deposit critical=power(37%) energy=100
t=8191 A1 deposit critical=power(37%) energy=100
t=8387 A0 gather critical=power(35%) energy=100
t=8423 A0 gather critical=power(35%) energy=100
t=8439 A1 noop critical=power(35%) energy=100
t=8459 A0 gather critical=power(35%) energy=99
t=8487 A1 gather critical=power(35%) energy=100
t=8497 A0 gather critical=power(35%) energy=99
t=8519 A1 gather critical=power(35%) energy=100
t=8550 A1 gather critical=power(34%) energy=99
t=8579 A1 gather critical=power(34%) energy=99
t=8778 A0 noop critical=power(33%) energy=94
t=8796 A0 process critical=power(33%) energy=96
t=8858 A1 noop critical=power(33%) energy=94
t=8884 A0 deposit critical=power(32%) energy=100
t=8906 A1 process critical=power(35%) energy=100
t=8919 A0 process critical=power(35%) energy=100
t=8943 A1 deposit critical=power(35%) energy=100
t=8964 A1 process critical=power(36%) energy=100
t=8970 A0 deposit critical=power(36%) energy=100
t=8987 A0 process critical=power(37%) energy=100
t=8997 A1 deposit critical=power(37%) energy=100
t=9017 A1 process critical=power(38%) energy=100
t=9034 A0 deposit critical=power(37%) energy=100
t=9048 A0 process critical=power(38%) energy=100
t=9069 A1 deposit critical=power(38%) energy=100
t=9091 A1 process critical=biofilter(38%) energy=100
t=9107 A0 deposit critical=biofilter(38%) energy=100
t=9145 A1 deposit critical=biofilter(38%) energy=100
t=9410 A0 gather critical=thermal(38%) energy=100
t=9438 A0 gather critical=thermal(38%) energy=99
t=9446 A1 gather critical=thermal(38%) energy=100
t=9458 A0 gather critical=thermal(38%) energy=99
t=9487 A1 gather critical=thermal(37%) energy=99
t=9491 A0 gather critical=thermal(37%) energy=98
t=9510 A1 gather critical=thermal(37%) energy=99
t=9543 A1 gather critical=thermal(37%) energy=98
t=9887 A0 noop critical=thermal(36%) energy=91
t=9905 A0 process critical=thermal(36%) energy=94
t=9936 A1 noop critical=thermal(36%) energy=92
t=9946 A0 deposit critical=thermal(36%) energy=99
t=9953 A1 process critical=power(36%) energy=95
t=9967 A0 process critical=power(36%) energy=100
t=9996 A1 deposit critical=power(36%) energy=100
t=10003 A1 process critical=power(35%) energy=100
t=10030 A0 deposit critical=power(35%) energy=100
t=10043 A0 process critical=power(35%) energy=100
t=10057 A1 deposit critical=power(35%) energy=100
t=10072 A1 process critical=power(35%) energy=100
t=10095 A0 deposit critical=power(35%) energy=100
t=10111 A0 process critical=power(35%) energy=100
t=10123 A1 deposit critical=power(35%) energy=100
t=10139 A1 process critical=power(35%) energy=100
t=10152 A0 deposit critical=power(35%) energy=100
t=10192 A1 deposit critical=power(34%) energy=100
t=10368 A0 gather critical=power(33%) energy=100
t=10384 A0 gather critical=power(33%) energy=100
t=10402 A0 gather critical=power(33%) energy=99
t=10413 A1 gather critical=power(33%) energy=100
t=10421 A0 gather critical=power(33%) energy=99
t=10447 A1 gather critical=power(33%) energy=100
t=10484 A1 gather critical=power(33%) energy=99
t=10505 A1 gather critical=power(32%) energy=99
t=10703 A0 noop critical=power(31%) energy=92
t=10717 A0 process critical=power(31%) energy=94
t=10755 A1 noop critical=power(31%) energy=90
t=10761 A0 deposit critical=power(31%) energy=100
t=10775 A1 process critical=power(34%) energy=93
t=10805 A0 process critical=power(34%) energy=100
t=10813 A1 deposit critical=power(34%) energy=98
t=10829 A1 process critical=power(34%) energy=100
t=10838 A0 deposit critical=power(34%) energy=100
t=10854 A0 process critical=power(35%) energy=100
t=10864 A1 deposit critical=power(35%) energy=100
t=10879 A1 process critical=biofilter(35%) energy=100
t=10895 A0 deposit critical=biofilter(35%) energy=100
t=10912 A0 process critical=biofilter(35%) energy=100
t=10936 A1 deposit critical=biofilter(35%) energy=100
t=10959 A1 process critical=biofilter(35%) energy=100
t=10986 A0 deposit critical=biofilter(35%) energy=100
t=11002 A1 deposit critical=biofilter(35%) energy=100
t=11268 A0 gather critical=biofilter(35%) energy=100
t=11285 A0 gather critical=biofilter(35%) energy=99
t=11310 A1 gather critical=biofilter(34%) energy=100
t=11325 A0 gather critical=biofilter(34%) energy=99
t=11339 A1 gather critical=biofilter(34%) energy=99
t=11364 A0 gather critical=biofilter(34%) energy=98
t=11382 A1 gather critical=biofilter(34%) energy=99
t=11414 A1 gather critical=biofilter(34%) energy=98
t=11761 A0 noop critical=biofilter(34%) energy=93
t=11779 A1 noop critical=biofilter(34%) energy=90
t=11801 A0 process critical=biofilter(34%) energy=99
t=11814 A1 process critical=biofilter(34%) energy=95
t=11843 A0 deposit critical=biofilter(34%) energy=100
t=11858 A0 process critical=power(34%) energy=100
t=11880 A1 deposit critical=power(34%) energy=100
t=11903 A1 process critical=power(34%) energy=100
t=11916 A0 deposit critical=power(34%) energy=100
t=11929 A0 process critical=power(34%) energy=100
t=11946 A1 deposit critical=power(34%) energy=100
t=11959 A1 process critical=power(33%) energy=100
t=11977 A0 deposit critical=power(33%) energy=100
t=11985 A0 process critical=power(33%) energy=100
t=12002 A1 deposit critical=power(33%) energy=100
t=12026 A1 process critical=power(33%) energy=100
t=12051 A0 deposit critical=power(33%) energy=100
t=12078 A1 deposit critical=power(33%) energy=100
t=12267 A0 gather critical=power(32%) energy=100
t=12291 A1 gather critical=power(31%) energy=100
t=12304 A0 gather critical=power(31%) energy=100
t=12332 A1 gather critical=power(31%) energy=100
t=12352 A0 gather critical=power(31%) energy=99
t=12363 A1 gather critical=power(31%) energy=99
t=12418 A1 gather critical=power(31%) energy=99
t=12610 A0 noop critical=power(29%) energy=91
t=12614 A0 process critical=power(29%) energy=92
t=12646 A0 deposit critical=power(29%) energy=96
t=12664 A1 noop critical=power(32%) energy=91
t=12676 A0 process critical=power(32%) energy=100
t=12689 A1 process critical=power(32%) energy=94
t=12711 A0 deposit critical=power(32%) energy=100
t=12729 A0 process critical=power(33%) energy=100
t=12748 A1 deposit critical=power(33%) energy=100
t=12757 A1 process critical=power(34%) energy=100
t=12779 A0 deposit critical=power(33%) energy=100
t=12830 A1 deposit critical=power(34%) energy=100
t=12851 A1 process critical=power(35%) energy=100
t=12896 A1 deposit critical=power(35%) energy=100
t=12909 A1 process critical=power(36%) energy=100
t=12950 A1 deposit critical=power(35%) energy=100
t=13002 A0 gather critical=power(36%) energy=100
t=13019 A0 gather critical=power(36%) energy=100
t=13038 A0 gather critical=power(36%) energy=99
t=13064 A0 gather critical=power(36%) energy=99
t=13170 A1 gather critical=power(35%) energy=100
t=13190 A1 gather critical=power(35%) energy=100
t=13212 A1 gather critical=power(35%) energy=99
t=13234 A1 gather critical=power(35%) energy=99
t=13315 A0 noop critical=power(34%) energy=91
t=13338 A0 process critical=power(34%) energy=94
t=13371 A0 deposit critical=power(34%) energy=99
t=13380 A0 process critical=power(36%) energy=100
t=13434 A0 deposit critical=power(35%) energy=100
t=13448 A0 process critical=power(36%) energy=100
t=13491 A1 noop critical=power(36%) energy=91
t=13507 A0 deposit critical=power(36%) energy=100
t=13530 A1 process critical=power(37%) energy=97
t=13545 A0 process critical=power(37%) energy=100
t=13570 A1 deposit critical=power(37%) energy=100
t=13591 A1 process critical=power(37%) energy=100
t=13622 A0 deposit critical=power(37%) energy=100
t=13659 A1 deposit critical=power(38%) energy=100
t=13692 A1 process critical=power(39%) energy=100
t=13738 A1 deposit critical=power(39%) energy=100
t=13764 A1 process critical=power(39%) energy=100
t=13802 A1 deposit critical=power(39%) energy=100
t=13879 A0 gather critical=power(40%) energy=100
t=13902 A0 gather critical=power(40%) energy=100
t=13919 A0 gather critical=power(39%) energy=99
t=13939 A0 gather critical=power(39%) energy=99
t=14021 A1 gather critical=power(39%) energy=100
t=14048 A1 gather critical=power(39%) energy=100
t=14074 A1 gather critical=power(38%) energy=99
t=14098 A1 gather critical=power(38%) energy=99
t=14197 A0 noop critical=power(38%) energy=91
t=14208 A0 process critical=power(38%) energy=93
t=14247 A0 deposit critical=power(37%) energy=98
t=14263 A0 process critical=power(39%) energy=100
t=14303 A0 deposit critical=power(39%) energy=100
t=14322 A0 process critical=power(40%) energy=100
t=14362 A1 noop critical=power(40%) energy=92
t=14404 A0 deposit critical=power(39%) energy=100
t=14416 A1 process critical=power(40%) energy=100
t=14419 A0 process critical=power(40%) energy=100
t=14448 A1 deposit critical=power(40%) energy=100
t=14460 A1 process critical=power(41%) energy=100
t=14486 A0 deposit critical=power(41%) energy=100
t=14516 A1 deposit critical=power(42%) energy=100
t=14537 A1 process critical=thermal(42%) energy=100
t=14577 A1 deposit critical=thermal(42%) energy=100
t=14593 A1 process critical=thermal(42%) energy=100
t=14631 A1 deposit critical=thermal(42%) energy=100
t=14690 A0 gather critical=thermal(42%) energy=100
t=14723 A0 gather critical=thermal(42%) energy=100
t=14744 A0 gather critical=thermal(42%) energy=99
t=14780 A0 gather critical=thermal(42%) energy=99
t=14820 A1 gather critical=thermal(41%) energy=100
t=14836 A1 gather critical=thermal(41%) energy=99
t=14874 A1 gather critical=thermal(41%) energy=98
t=14905 A1 gather critical=thermal(41%) energy=97
t=15049 A0 noop critical=thermal(41%) energy=93
t=15067 A0 process critical=thermal(41%) energy=96
t=15115 A0 deposit critical=thermal(40%) energy=100
t=15129 A1 noop critical=thermal(40%) energy=90
t=15148 A0 process critical=thermal(40%) energy=100
t=15163 A1 process critical=thermal(40%) energy=95
t=15193 A0 deposit critical=thermal(40%) energy=100
t=15199 A1 deposit critical=thermal(40%) energy=100
t=15225 A0 process critical=biofilter(42%) energy=100
t=15244 A1 process critical=biofilter(42%) energy=100
t=15264 A0 deposit critical=biofilter(42%) energy=100
t=15279 A0 process critical=biofilter(42%) energy=100
t=15301 A1 deposit critical=biofilter(42%) energy=100
t=15314 A1 process critical=biofilter(42%) energy=100
t=15328 A0 deposit critical=biofilter(42%) energy=100
t=15352 A1 deposit critical=biofilter(42%) energy=100
t=15363 A1 process critical=biofilter(42%) energy=100
t=15405 A1 deposit critical=biofilter(41%) energy=100
t=15606 A0 gather critical=biofilter(41%) energy=100
t=15633 A0 gather critical=biofilter(41%) energy=99
t=15651 A0 gather critical=biofilter(41%) energy=99
t=15674 A0 gather critical=biofilter(41%) energy=98
t=15731 A1 gather critical=biofilter(41%) energy=100
t=15749 A1 gather critical=biofilter(41%) energy=99
t=15765 A1 gather critical=biofilter(41%) energy=99
t=15784 A1 gather critical=biofilter(41%) energy=98
t=16074 A0 noop critical=power(40%) energy=92
t=16076 A0 process critical=power(40%) energy=93
t=16113 A0 deposit critical=power(40%) energy=97
t=16129 A0 process critical=power(40%) energy=100
t=16172 A1 noop critical=power(40%) energy=93
t=16178 A0 deposit critical=power(40%) energy=100
t=16192 A1 process critical=power(39%) energy=96
t=16200 A0 process critical=power(39%) energy=100
t=16225 A1 deposit critical=power(39%) energy=100
t=16246 A1 process critical=power(39%) energy=100
t=16267 A0 deposit critical=power(39%) energy=100
t=16284 A0 process critical=power(39%) energy=100
t=16303 A1 deposit critical=power(39%) energy=100
t=16310 A1 process critical=power(39%) energy=100
t=16323 A0 deposit critical=power(39%) energy=100
t=16358 A1 deposit critical=power(38%) energy=100
t=16371 A1 process critical=power(38%) energy=100
t=16403 A1 deposit critical=power(38%) energy=100
t=16535 A0 gather critical=power(37%) energy=100
t=16570 A0 gather critical=power(37%) energy=100
t=16611 A0 gather critical=power(37%) energy=99
t=16627 A1 noop critical=power(37%) energy=100
t=16638 A0 gather critical=power(37%) energy=99
t=16646 A1 gather critical=power(37%) energy=100
t=16688 A1 gather critical=power(36%) energy=100
t=16715 A1 gather critical=power(36%) energy=99
t=16737 A1 gather critical=power(36%) energy=99
t=16888 A0 noop critical=power(35%) energy=91
t=16889 A0 process critical=power(35%) energy=91
t=16932 A0 deposit critical=power(35%) energy=97
t=16959 A0 process critical=power(38%) energy=100
t=16988 A1 noop critical=power(38%) energy=91
t=17015 A1 process critical=power(37%) energy=95
t=17017 A0 deposit critical=power(37%) energy=100
t=17020 A0 process critical=power(38%) energy=100
t=17056 A1 deposit critical=power(38%) energy=100
t=17069 A0 deposit critical=power(39%) energy=100
t=17079 A1 process critical=power(40%) energy=100
t=17099 A0 process critical=power(40%) energy=100
t=17120 A1 deposit critical=power(40%) energy=100
t=17128 A1 process critical=power(41%) energy=100
t=17153 A0 deposit critical=power(41%) energy=100
t=17178 A1 deposit critical=power(41%) energy=100
t=17206 A1 process critical=thermal(41%) energy=100
t=17258 A1 deposit critical=thermal(41%) energy=100
t=17369 A0 gather critical=thermal(41%) energy=100
t=17394 A0 gather critical=thermal(41%) energy=100
t=17415 A0 gather critical=thermal(41%) energy=99
t=17429 A1 gather critical=thermal(41%) energy=100
t=17445 A0 gather critical=thermal(41%) energy=99
t=17456 A1 gather critical=thermal(41%) energy=99
t=17488 A1 gather critical=thermal(40%) energy=98
t=17517 A1 gather critical=thermal(40%) energy=97
t=17712 A0 noop critical=thermal(40%) energy=91
t=17732 A0 process critical=thermal(40%) energy=94
t=17769 A1 noop critical=thermal(39%) energy=95
t=17785 A0 deposit critical=thermal(39%) energy=100
t=17793 A1 process critical=thermal(39%) energy=98
t=17808 A0 process critical=thermal(39%) energy=100
t=17825 A1 deposit critical=thermal(39%) energy=100
t=17846 A1 process critical=thermal(41%) energy=100
t=17852 A0 deposit critical=thermal(41%) energy=100
t=17869 A0 process critical=thermal(41%) energy=100
t=17891 A1 deposit critical=thermal(41%) energy=100
t=17915 A1 process critical=thermal(42%) energy=100
t=17933 A0 deposit critical=power(42%) energy=100
t=17934 A0 process critical=thermal(42%) energy=100
t=17955 A1 deposit critical=thermal(42%) energy=100
t=17980 A1 process critical=power(42%) energy=100
