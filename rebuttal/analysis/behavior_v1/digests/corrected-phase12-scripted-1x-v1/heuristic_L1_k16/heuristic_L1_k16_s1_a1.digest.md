## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k16/s1_a1 controller=heuristic condition=heuristic_L1_k16 config=level1_1x arm=k16 K=16 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=29.02 cv=1.21 dispatches=621 log_steps=536 deposits(bin)=162
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8915 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=33 B=17 (OBS t=2010) I=100.0
t=3600 20% T=26 P=21 B=30 (OBS t=3504) I=100.0
t=5400 30% T=27 P=29 B=26 (OBS t=5510) I=100.0
t=7200 40% T=38 P=29 B=32 (OBS t=7002) I=100.0
t=9000 50% T=30 P=29 B=28 (OBS t=9018) I=100.0
t=10800 60% T=25 P=25 B=41 (OBS t=11013) I=100.0
t=12600 70% T=24 P=24 B=38 (OBS t=12521) I=100.0
t=14400 80% T=25 P=20 B=35 (OBS t=14511) I=100.0
t=16200 90% T=21 P=22 B=32 (OBS t=16003) I=100.0
t=18000 100% T=21 P=19 B=29 (OBS t=18025) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=628 biofilter first <= 25% (controller critical= readout)
t=812 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-845 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 153t in 4 spans
t=845-1677 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 122t in 3 spans
t=1677-2776 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 194t in 4 spans
t=2776-3218 A0.C4 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 38t in 1 spans
t=3218-4110 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 139t in 4 spans
t=4110-4949 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 147t in 4 spans
t=4949-5775 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 127t in 3 spans
t=5775-6805 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 109t in 3 spans
t=6805-7636 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 147t in 4 spans
t=7636-8434 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 97t in 3 spans
t=8434-9405 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 96t in 2 spans
t=9405-10274 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 143t in 3 spans
t=10274-11112 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 143t in 2 spans
t=11112-11971 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 170t in 4 spans
t=11971-12426 A0.C15 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 31t in 1 spans
t=12426-13258 A0.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 114t in 3 spans
t=13258-14123 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 91t in 2 spans
t=14123-14981 A0.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 95t in 3 spans
t=14981-15829 A0.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 159t in 4 spans
t=15829-16626 A0.C20 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 146t in 4 spans
t=16626-17435 A0.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 71t in 2 spans
t=17435-18000 A0.C22 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x1
t=0-18000 A0 SUMMARY cycles=22 gathers/trip={1: 2, 4: 20} zone_lanes={'T': 22, 'P': 48, 'B/T': 12} mean_cycle=817t idle=2532t (14.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 82, 'noop': 22, 'process': 79, 'deposit': 78}
t=47-873 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 173t in 4 spans
t=873-1711 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 162t in 4 spans
t=1711-2816 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 210t in 5 spans
t=2816-3558 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 110t in 3 spans
t=3558-4432 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 159t in 3 spans
t=4432-5245 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 124t in 3 spans
t=5245-6262 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 84t in 2 spans
t=6262-6996 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 72t in 2 spans
t=6996-7862 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 204t in 5 spans
t=7862-8648 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 121t in 4 spans
t=8648-9669 A1.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 187t in 4 spans
t=9669-10442 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 31t in 1 spans
t=10442-11196 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 178t in 5 spans
t=11196-12089 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 191t in 5 spans
t=12089-12894 A1.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 157t in 4 spans
t=12894-13735 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 82t in 2 spans
t=13735-14587 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 95t in 2 spans
t=14587-15403 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 101t in 3 spans
t=15403-16166 A1.C19 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 101t in 3 spans
t=16166-17040 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 135t in 3 spans
t=17040-17850 A1.C21 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 83t in 2 spans
t=17850-18000 A1.C22 Z0>Z3 150t | ABORTED no gather
t=0-18000 A1 SUMMARY cycles=22 gathers/trip={0: 1, 4: 21} zone_lanes={'T': 24, 'P': 48, 'B/T': 12} mean_cycle=816t idle=2787t (15.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 84, 'noop': 21, 'process': 84, 'deposit': 84}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17667-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17667 A1 process critical=power(19%) energy=100
t=17684 A0 gather critical=power(19%) energy=99
t=17706 A1 deposit critical=power(18%) energy=100
t=17727 A0 gather critical=power(19%) energy=99
t=17737 A1 process critical=power(19%) energy=100
t=17772 A1 deposit critical=power(19%) energy=100
t=17776 A1 process critical=power(20%) energy=100
t=17816 A1 deposit critical=power(20%) energy=100
t=17972 A0 noop critical=power(19%) energy=90
t=17996 A0 process critical=power(19%) energy=94

## C. CONTROLLER TURN USE
t=0-1800 log_steps=54 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=42 | per-agent A0:27 A1:27
t=1800-3600 log_steps=47 {'gather': 17, 'noop': 4, 'process': 13, 'deposit': 13} bin_action_starts=39 | per-agent A0:21 A1:26
t=3600-5400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=5400-7200 log_steps=53 {'noop': 4, 'process': 16, 'gather': 17, 'deposit': 16} bin_action_starts=41 | per-agent A0:26 A1:27
t=7200-9000 log_steps=55 {'gather': 19, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=44 | per-agent A0:26 A1:29
t=9000-10800 log_steps=54 {'noop': 5, 'process': 17, 'deposit': 16, 'gather': 16} bin_action_starts=41 | per-agent A0:28 A1:26
t=10800-12600 log_steps=51 {'deposit': 17, 'process': 16, 'noop': 5, 'gather': 13} bin_action_starts=38 | per-agent A0:24 A1:27
t=12600-14400 log_steps=57 {'gather': 19, 'process': 17, 'deposit': 17, 'noop': 4} bin_action_starts=44 | per-agent A0:29 A1:28
t=14400-16200 log_steps=59 {'process': 19, 'gather': 17, 'deposit': 19, 'noop': 4} bin_action_starts=46 | per-agent A0:27 A1:32
t=16200-18000 log_steps=54 {'noop': 5, 'process': 17, 'gather': 16, 'deposit': 16} bin_action_starts=41 | per-agent A0:28 A1:26
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 2000:1 3000:1 4000:1 5000:2 8000:1 9000:1 10000:1 11000:2 12000:1 15000:3 16000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 18/166

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=27 A1 move_to critical=thermal(20%) energy=100
t=173 A0 gather critical=thermal(19%) energy=100
t=198 A1 gather critical=thermal(19%) energy=100
t=213 A0 gather critical=thermal(19%) energy=99
t=217 A1 gather critical=thermal(19%) energy=99
t=237 A0 gather critical=thermal(19%) energy=98
t=256 A1 gather critical=thermal(19%) energy=98
t=291 A0 gather critical=thermal(19%) energy=97
t=309 A1 gather critical=thermal(19%) energy=97
t=529 A0 noop critical=thermal(18%) energy=92
t=551 A1 noop critical=thermal(18%) energy=91
t=569 A0 process critical=thermal(18%) energy=98
t=594 A1 process critical=thermal(18%) energy=97
t=610 A0 deposit critical=thermal(18%) energy=100
t=628 A0 process critical=biofilter(19%) energy=100
t=649 A1 deposit critical=biofilter(19%) energy=100
t=656 A1 process critical=biofilter(19%) energy=100
t=669 A0 deposit critical=biofilter(19%) energy=100
t=681 A0 process critical=biofilter(19%) energy=100
t=713 A1 deposit critical=biofilter(19%) energy=100
t=728 A0 deposit critical=biofilter(19%) energy=100
t=749 A1 process critical=biofilter(19%) energy=100
t=770 A0 process critical=biofilter(19%) energy=100
t=784 A1 deposit critical=biofilter(19%) energy=100
t=788 A1 process critical=biofilter(19%) energy=100
t=812 A0 deposit critical=power(19%) energy=100
t=847 A1 deposit critical=power(18%) energy=100
t=1031 A0 gather critical=power(17%) energy=100
t=1056 A1 gather critical=power(17%) energy=100
t=1069 A0 gather critical=power(16%) energy=100
t=1074 A1 gather critical=power(16%) energy=100
t=1106 A0 gather critical=power(16%) energy=99
t=1108 A1 gather critical=power(16%) energy=99
t=1123 A0 gather critical=power(16%) energy=99
t=1131 A1 gather critical=power(16%) energy=99
t=1383 A0 noop critical=power(14%) energy=92
t=1391 A1 noop critical=power(14%) energy=91
t=1403 A0 process critical=power(14%) energy=95
t=1418 A1 process critical=power(14%) energy=95
t=1444 A0 deposit critical=power(13%) energy=100
t=1461 A0 process critical=power(16%) energy=100
t=1477 A1 deposit critical=power(16%) energy=100
t=1496 A1 process critical=biofilter(17%) energy=100
t=1498 A0 deposit critical=biofilter(17%) energy=100
t=1524 A0 process critical=biofilter(17%) energy=100
t=1531 A1 deposit critical=biofilter(17%) energy=100
t=1551 A1 process critical=biofilter(17%) energy=100
t=1558 A0 deposit critical=biofilter(17%) energy=100
t=1566 A0 process critical=biofilter(17%) energy=100
t=1610 A1 deposit critical=biofilter(17%) energy=100
t=1632 A0 deposit critical=biofilter(17%) energy=100
t=1643 A1 process critical=biofilter(17%) energy=100
t=1680 A1 deposit critical=biofilter(17%) energy=100
t=1934 A0 gather critical=biofilter(17%) energy=100
t=1961 A0 gather critical=biofilter(17%) energy=99
t=1978 A1 gather critical=biofilter(17%) energy=100
t=1994 A0 gather critical=biofilter(17%) energy=99
t=2010 A1 gather critical=biofilter(17%) energy=99
t=2020 A0 gather critical=biofilter(17%) energy=98
t=2045 A1 gather critical=biofilter(16%) energy=99
t=2082 A1 gather critical=biofilter(16%) energy=98
t=2426 A0 noop critical=biofilter(16%) energy=92
t=2442 A0 process critical=biofilter(16%) energy=94
t=2466 A1 noop critical=biofilter(16%) energy=93
t=2492 A1 process critical=biofilter(16%) energy=96
t=2515 A0 deposit critical=biofilter(16%) energy=100
t=2542 A0 process critical=biofilter(18%) energy=100
t=2554 A1 deposit critical=biofilter(18%) energy=100
t=2561 A1 process critical=biofilter(20%) energy=100
t=2581 A0 deposit critical=biofilter(20%) energy=100
t=2618 A0 process critical=biofilter(21%) energy=100
t=2637 A1 deposit critical=biofilter(21%) energy=100
t=2644 A1 process critical=biofilter(23%) energy=100
t=2662 A0 deposit critical=biofilter(23%) energy=100
t=2689 A0 process critical=thermal(24%) energy=100
t=2697 A1 deposit critical=thermal(24%) energy=100
t=2719 A1 process critical=thermal(24%) energy=100
t=2730 A0 deposit critical=thermal(24%) energy=100
t=2778 A1 deposit critical=thermal(24%) energy=100
t=2926 A0 gather critical=thermal(23%) energy=100
t=2966 A1 gather critical=thermal(23%) energy=100
t=2983 A1 gather critical=thermal(23%) energy=99
t=3001 A1 gather critical=thermal(23%) energy=98
t=3040 A1 gather critical=thermal(23%) energy=97
t=3119 A0 noop critical=thermal(22%) energy=90
t=3130 A0 process critical=thermal(22%) energy=92
t=3170 A0 deposit critical=thermal(22%) energy=97
t=3275 A1 noop critical=power(23%) energy=92
t=3288 A1 process critical=power(23%) energy=94
t=3322 A1 deposit critical=power(22%) energy=99
t=3352 A1 process critical=power(22%) energy=100
t=3384 A1 deposit critical=power(22%) energy=100
t=3402 A1 process critical=power(22%) energy=100
t=3425 A0 gather critical=power(22%) energy=100
t=3455 A1 deposit critical=power(21%) energy=100
t=3470 A0 gather critical=power(21%) energy=100
t=3483 A1 process critical=power(21%) energy=100
t=3504 A0 gather critical=power(21%) energy=99
t=3515 A1 deposit critical=power(21%) energy=100
t=3551 A0 gather critical=power(21%) energy=99
t=3738 A1 gather critical=power(19%) energy=100
t=3763 A1 gather critical=power(19%) energy=100
t=3785 A1 gather critical=power(19%) energy=99
t=3807 A0 noop critical=power(19%) energy=91
t=3830 A1 gather critical=power(18%) energy=99
t=3838 A0 process critical=power(18%) energy=96
t=3881 A0 deposit critical=power(18%) energy=100
t=3904 A0 process critical=power(21%) energy=100
t=3946 A0 deposit critical=power(20%) energy=100
t=3963 A0 process critical=power(23%) energy=100
t=4016 A0 deposit critical=power(23%) energy=100
t=4036 A0 process critical=thermal(25%) energy=100
t=4072 A0 deposit critical=thermal(25%) energy=100
t=4098 A1 noop critical=thermal(25%) energy=91
t=4109 A1 process critical=thermal(25%) energy=92
t=4144 A1 deposit critical=thermal(24%) energy=97
t=4163 A1 process critical=thermal(24%) energy=100
t=4196 A1 deposit critical=thermal(24%) energy=100
t=4220 A1 process critical=thermal(24%) energy=100
t=4276 A0 gather critical=thermal(24%) energy=100
t=4293 A1 deposit critical=thermal(24%) energy=100
t=4308 A0 gather critical=thermal(24%) energy=99
t=4322 A1 process critical=thermal(24%) energy=100
t=4335 A0 gather critical=thermal(24%) energy=98
t=4363 A1 deposit critical=thermal(24%) energy=100
t=4390 A0 gather critical=thermal(24%) energy=97
t=4583 A1 gather critical=thermal(23%) energy=100
t=4610 A1 gather critical=thermal(23%) energy=99
t=4642 A0 noop critical=thermal(23%) energy=93
t=4664 A1 gather critical=thermal(23%) energy=98
t=4676 A0 process critical=thermal(22%) energy=98
t=4692 A1 gather critical=thermal(22%) energy=97
t=4717 A0 deposit critical=thermal(22%) energy=100
t=4765 A0 process critical=thermal(23%) energy=100
t=4798 A0 deposit critical=thermal(23%) energy=100
t=4821 A0 process critical=thermal(24%) energy=100
t=4856 A0 deposit critical=thermal(24%) energy=100
t=4871 A0 process critical=thermal(25%) energy=100
t=4924 A0 deposit critical=thermal(25%) energy=100
t=4949 A1 noop critical=thermal(25%) energy=92
t=4964 A1 process critical=thermal(25%) energy=94
t=5009 A1 deposit critical=thermal(25%) energy=100
t=5035 A1 process critical=thermal(26%) energy=100
t=5067 A1 deposit critical=thermal(26%) energy=100
t=5082 A1 process critical=thermal(27%) energy=100
t=5108 A0 gather critical=thermal(27%) energy=100
t=5122 A1 deposit critical=thermal(27%) energy=100
t=5144 A1 process critical=biofilter(27%) energy=100
t=5166 A0 gather critical=biofilter(27%) energy=99
t=5185 A1 deposit critical=biofilter(27%) energy=100
t=5210 A0 gather critical=biofilter(27%) energy=98
t=5234 A0 gather critical=biofilter(27%) energy=97
t=5475 A0 noop critical=biofilter(27%) energy=93
t=5491 A0 process critical=biofilter(27%) energy=95
t=5510 A1 gather critical=biofilter(26%) energy=100
t=5523 A0 deposit critical=biofilter(26%) energy=99
t=5538 A0 process critical=biofilter(26%) energy=100
t=5564 A1 gather critical=biofilter(26%) energy=99
t=5585 A0 deposit critical=biofilter(26%) energy=100
t=5597 A1 gather critical=biofilter(26%) energy=99
t=5627 A0 process critical=biofilter(26%) energy=100
t=5628 A1 gather critical=biofilter(26%) energy=98
t=5666 A0 deposit critical=biofilter(26%) energy=100
t=5690 A0 process critical=biofilter(26%) energy=100
t=5741 A0 deposit critical=biofilter(26%) energy=100
t=5992 A1 noop critical=power(25%) energy=90
t=6014 A1 process critical=power(25%) energy=93
t=6038 A0 gather critical=power(25%) energy=100
t=6057 A1 deposit critical=power(25%) energy=99
t=6068 A0 gather critical=power(24%) energy=99
t=6080 A1 process critical=power(24%) energy=100
t=6098 A0 gather critical=power(24%) energy=99
t=6111 A1 deposit critical=power(24%) energy=100
t=6115 A1 process critical=power(24%) energy=100
t=6131 A0 gather critical=power(24%) energy=98
t=6150 A1 deposit critical=power(24%) energy=100
t=6193 A1 process critical=power(23%) energy=100
t=6233 A1 deposit critical=power(23%) energy=100
t=6446 A1 gather critical=power(21%) energy=100
t=6462 A1 gather critical=power(21%) energy=100
t=6484 A1 gather critical=power(21%) energy=99
t=6500 A1 gather critical=power(21%) energy=99
t=6538 A0 noop critical=power(21%) energy=91
t=6549 A0 process critical=power(21%) energy=93
t=6590 A0 deposit critical=power(20%) energy=98
t=6615 A0 process critical=power(20%) energy=100
t=6649 A0 deposit critical=power(20%) energy=100
t=6670 A0 process critical=power(20%) energy=100
t=6701 A0 deposit critical=power(19%) energy=100
t=6707 A0 process critical=power(19%) energy=100
t=6748 A1 noop critical=power(19%) energy=91
t=6767 A0 deposit critical=power(19%) energy=100
t=6784 A1 process critical=power(19%) energy=96
t=6823 A1 deposit critical=power(18%) energy=100
t=6850 A1 process critical=power(21%) energy=100
t=6882 A1 deposit critical=power(21%) energy=100
t=6893 A1 process critical=power(24%) energy=100
t=6926 A1 deposit critical=power(24%) energy=100
t=6941 A1 process critical=power(27%) energy=100
t=6973 A1 deposit critical=power(26%) energy=100
t=7002 A0 gather critical=power(29%) energy=100
t=7034 A0 gather critical=power(29%) energy=100
t=7055 A0 gather critical=power(29%) energy=99
t=7073 A0 gather critical=power(28%) energy=99
t=7177 A1 gather critical=power(28%) energy=100
t=7200 A1 gather critical=power(27%) energy=100
t=7227 A1 gather critical=power(27%) energy=99
t=7265 A1 gather critical=power(27%) energy=99
t=7326 A0 noop critical=power(26%) energy=90
t=7360 A0 process critical=power(26%) energy=95
t=7395 A0 deposit critical=power(26%) energy=100
t=7413 A0 process critical=power(27%) energy=100
t=7452 A0 deposit critical=power(26%) energy=100
t=7476 A0 process critical=power(27%) energy=100
t=7510 A0 deposit critical=power(27%) energy=100
t=7518 A1 noop critical=power(28%) energy=91
t=7538 A0 process critical=power(28%) energy=100
t=7560 A1 process critical=power(28%) energy=97
t=7588 A0 deposit critical=power(27%) energy=100
t=7636 A1 deposit critical=power(28%) energy=100
t=7651 A1 process critical=power(29%) energy=100
t=7692 A1 deposit critical=power(28%) energy=100
t=7713 A1 process critical=power(29%) energy=100
t=7758 A1 deposit critical=power(29%) energy=100
t=7779 A1 process critical=power(30%) energy=100
t=7809 A0 gather critical=power(30%) energy=100
t=7826 A1 deposit critical=power(29%) energy=100
t=7834 A0 gather critical=power(30%) energy=100
t=7861 A0 gather critical=power(30%) energy=99
t=7886 A0 gather critical=power(30%) energy=99
t=8045 A1 gather critical=power(29%) energy=100
t=8077 A1 gather critical=power(28%) energy=100
t=8094 A1 gather critical=power(28%) energy=99
t=8111 A1 gather critical=power(28%) energy=99
t=8158 A0 noop critical=power(28%) energy=93
t=8183 A0 process critical=power(28%) energy=97
t=8234 A0 deposit critical=power(27%) energy=100
t=8235 A0 process critical=power(28%) energy=100
t=8285 A0 deposit critical=power(28%) energy=100
t=8308 A0 process critical=power(29%) energy=100
t=8339 A0 deposit critical=power(28%) energy=100
t=8355 A0 process critical=power(29%) energy=100
t=8371 A1 noop critical=power(29%) energy=92
t=8387 A1 process critical=power(29%) energy=95
t=8395 A0 deposit critical=power(29%) energy=100
t=8427 A1 deposit critical=biofilter(29%) energy=100
t=8451 A1 process critical=biofilter(29%) energy=100
t=8495 A1 deposit critical=biofilter(29%) energy=100
t=8507 A1 process critical=biofilter(29%) energy=100
t=8549 A1 deposit critical=biofilter(29%) energy=100
t=8565 A1 process critical=biofilter(29%) energy=100
t=8603 A1 deposit critical=biofilter(29%) energy=100
t=8687 A0 gather critical=biofilter(29%) energy=100
t=8723 A0 gather critical=biofilter(29%) energy=99
t=8741 A0 gather critical=biofilter(29%) energy=99
t=8757 A0 gather critical=biofilter(29%) energy=98
t=8902 A1 gather critical=biofilter(29%) energy=100
t=8918 A1 gather critical=biofilter(29%) energy=99
t=8938 A1 gather critical=biofilter(29%) energy=99
t=8954 A1 gather critical=biofilter(29%) energy=98
t=9122 A0 noop critical=power(28%) energy=90
t=9143 A0 process critical=power(28%) energy=93
t=9182 A0 deposit critical=power(28%) energy=98
t=9185 A0 process critical=power(28%) energy=99
t=9229 A0 deposit critical=power(27%) energy=100
t=9244 A0 process critical=power(27%) energy=100
t=9275 A0 deposit critical=power(27%) energy=100
t=9288 A0 process critical=power(27%) energy=100
t=9331 A1 noop critical=power(26%) energy=90
t=9352 A0 deposit critical=power(26%) energy=100
t=9373 A1 process critical=power(26%) energy=96
t=9414 A1 deposit critical=power(26%) energy=100
t=9437 A1 process critical=power(26%) energy=100
t=9478 A1 deposit critical=power(25%) energy=100
t=9500 A1 process critical=power(25%) energy=100
t=9539 A1 deposit critical=power(25%) energy=100
t=9541 A1 process critical=power(25%) energy=100
t=9583 A0 gather critical=power(24%) energy=100
t=9600 A1 deposit critical=power(24%) energy=100
t=9626 A0 gather critical=power(24%) energy=100
t=9677 A0 gather critical=power(24%) energy=99
t=9698 A0 gather critical=power(23%) energy=99
t=9841 A1 gather critical=power(22%) energy=100
t=9878 A1 gather critical=power(22%) energy=100
t=9895 A1 gather critical=power(22%) energy=99
t=9919 A1 gather critical=power(22%) energy=99
t=9957 A0 noop critical=power(21%) energy=91
t=9999 A0 process critical=power(21%) energy=97
t=10031 A0 deposit critical=power(21%) energy=100
t=10043 A0 process critical=power(24%) energy=100
t=10082 A0 deposit critical=power(23%) energy=100
t=10108 A0 process critical=power(24%) energy=100
t=10141 A0 deposit critical=power(24%) energy=100
t=10158 A0 process critical=power(25%) energy=100
t=10202 A1 noop critical=power(24%) energy=91
t=10211 A0 deposit critical=power(24%) energy=100
t=10233 A1 process critical=power(25%) energy=95
t=10266 A1 deposit critical=power(25%) energy=100
t=10282 A1 process critical=thermal(25%) energy=100
t=10317 A1 deposit critical=thermal(25%) energy=100
t=10319 A1 process critical=thermal(25%) energy=100
t=10359 A1 deposit critical=thermal(25%) energy=100
t=10371 A1 process critical=thermal(25%) energy=100
t=10414 A1 deposit critical=thermal(25%) energy=100
t=10451 A0 gather critical=thermal(25%) energy=100
t=10476 A0 gather critical=thermal(25%) energy=100
t=10500 A0 gather critical=thermal(25%) energy=99
t=10523 A0 gather critical=thermal(25%) energy=99
t=10587 A1 gather critical=thermal(24%) energy=100
t=10608 A1 gather critical=thermal(24%) energy=99
t=10628 A1 gather critical=thermal(24%) energy=98
t=10647 A1 gather critical=thermal(24%) energy=97
t=10782 A0 noop critical=thermal(24%) energy=92
t=10783 A0 process critical=thermal(24%) energy=92
t=10819 A0 deposit critical=thermal(23%) energy=97
t=10835 A0 process critical=thermal(23%) energy=99
t=10878 A1 noop critical=thermal(23%) energy=92
t=10901 A0 deposit critical=thermal(23%) energy=100
t=10926 A1 process critical=thermal(23%) energy=99
t=10949 A0 process critical=thermal(23%) energy=100
t=10968 A1 deposit critical=thermal(23%) energy=100
t=10990 A1 process critical=thermal(25%) energy=100
t=11013 A0 deposit critical=thermal(25%) energy=100
t=11038 A0 process critical=thermal(25%) energy=100
t=11039 A1 deposit critical=thermal(25%) energy=100
t=11058 A1 process critical=power(26%) energy=100
t=11075 A0 deposit critical=power(25%) energy=100
t=11106 A1 deposit critical=power(26%) energy=100
t=11121 A1 process critical=power(26%) energy=100
t=11159 A1 deposit critical=power(26%) energy=100
t=11304 A0 gather critical=power(25%) energy=100
t=11326 A0 gather critical=power(24%) energy=100
t=11344 A0 gather critical=power(24%) energy=99
t=11373 A1 gather critical=power(24%) energy=100
t=11384 A0 gather critical=power(24%) energy=99
t=11407 A1 gather critical=power(24%) energy=100
t=11460 A1 gather critical=power(23%) energy=99
t=11487 A1 gather critical=power(23%) energy=99
t=11657 A0 noop critical=power(22%) energy=91
t=11661 A0 process critical=power(22%) energy=91
t=11697 A0 deposit critical=power(21%) energy=96
t=11716 A0 process critical=power(23%) energy=99
t=11758 A1 noop critical=power(23%) energy=94
t=11784 A0 deposit critical=power(23%) energy=100
t=11802 A1 process critical=power(24%) energy=100
t=11814 A0 process critical=power(24%) energy=100
t=11837 A1 deposit critical=power(23%) energy=100
t=11861 A1 process critical=power(24%) energy=100
t=11878 A0 deposit critical=power(24%) energy=100
t=11893 A0 process critical=power(25%) energy=100
t=11906 A1 deposit critical=power(25%) energy=100
t=11921 A1 process critical=thermal(25%) energy=100
t=11938 A0 deposit critical=thermal(25%) energy=100
t=11975 A1 deposit critical=thermal(25%) energy=100
t=11993 A1 process critical=thermal(25%) energy=100
t=12043 A1 deposit critical=thermal(25%) energy=100
t=12129 A0 gather critical=thermal(25%) energy=100
t=12239 A1 gather critical=thermal(24%) energy=100
t=12264 A1 gather critical=thermal(24%) energy=99
t=12302 A1 gather critical=thermal(24%) energy=98
t=12339 A0 noop critical=thermal(24%) energy=93
t=12344 A1 gather critical=thermal(24%) energy=97
t=12345 A0 process critical=thermal(24%) energy=93
t=12386 A0 deposit critical=thermal(24%) energy=99
t=12577 A1 noop critical=power(23%) energy=91
t=12600 A0 gather critical=power(23%) energy=100
t=12610 A1 process critical=power(23%) energy=96
t=12638 A0 gather critical=power(23%) energy=99
t=12644 A1 deposit critical=power(23%) energy=100
t=12660 A1 process critical=power(23%) energy=100
t=12687 A0 gather critical=power(23%) energy=98
t=12717 A1 deposit critical=power(22%) energy=100
t=12730 A0 gather critical=power(22%) energy=97
t=12752 A1 process critical=power(22%) energy=100
t=12813 A1 deposit critical=power(22%) energy=100
t=12814 A1 process critical=power(22%) energy=100
t=12867 A1 deposit critical=power(21%) energy=100
t=12982 A0 noop critical=power(20%) energy=90
t=12987 A0 process critical=power(20%) energy=91
t=13026 A0 deposit critical=power(20%) energy=96
t=13034 A0 process critical=power(20%) energy=97
t=13073 A1 gather critical=power(19%) energy=100
t=13082 A0 deposit critical=power(19%) energy=100
t=13103 A0 process critical=power(19%) energy=100
t=13129 A1 gather critical=power(19%) energy=100
t=13144 A0 deposit critical=power(19%) energy=100
t=13162 A1 gather critical=power(19%) energy=99
t=13182 A0 process critical=power(19%) energy=100
t=13194 A1 gather critical=power(19%) energy=99
t=13220 A0 deposit critical=power(18%) energy=100
t=13439 A0 gather critical=power(17%) energy=100
t=13469 A1 noop critical=power(16%) energy=92
t=13499 A0 gather critical=power(16%) energy=100
t=13523 A1 process critical=power(16%) energy=100
t=13540 A0 gather critical=power(16%) energy=99
t=13563 A1 deposit critical=power(16%) energy=100
t=13569 A0 gather critical=power(19%) energy=99
t=13581 A1 process critical=power(18%) energy=100
t=13616 A1 deposit critical=power(18%) energy=100
t=13623 A1 process critical=power(19%) energy=100
t=13657 A1 deposit critical=power(19%) energy=100
t=13668 A1 process critical=power(20%) energy=100
t=13704 A1 deposit critical=power(19%) energy=100
t=13840 A0 noop critical=power(19%) energy=90
t=13848 A0 process critical=power(19%) energy=92
t=13892 A0 deposit critical=power(19%) energy=98
t=13898 A0 process critical=power(20%) energy=98
t=13912 A1 gather critical=power(20%) energy=100
t=13948 A1 gather critical=power(19%) energy=100
t=13957 A0 deposit critical=power(19%) energy=100
t=13975 A0 process critical=power(20%) energy=100
t=13997 A1 gather critical=power(20%) energy=99
t=14013 A0 deposit critical=power(20%) energy=100
t=14028 A1 gather critical=power(21%) energy=99
t=14049 A0 process critical=power(21%) energy=100
t=14096 A0 deposit critical=power(20%) energy=100
t=14294 A0 gather critical=power(20%) energy=100
t=14303 A1 noop critical=power(20%) energy=91
t=14325 A1 process critical=power(19%) energy=94
t=14351 A0 gather critical=power(19%) energy=100
t=14380 A1 deposit critical=power(19%) energy=100
t=14396 A0 gather critical=power(20%) energy=99
t=14405 A1 process critical=power(20%) energy=100
t=14418 A0 gather critical=power(20%) energy=99
t=14446 A1 deposit critical=power(19%) energy=100
t=14480 A1 process critical=power(20%) energy=100
t=14511 A1 deposit critical=power(20%) energy=100
t=14516 A1 process critical=power(21%) energy=100
t=14548 A1 deposit critical=power(21%) energy=100
t=14710 A0 noop critical=power(20%) energy=92
t=14727 A0 process critical=power(20%) energy=95
t=14774 A1 gather critical=power(20%) energy=100
t=14784 A0 deposit critical=power(20%) energy=100
t=14796 A0 process critical=power(21%) energy=100
t=14818 A1 gather critical=power(21%) energy=100
t=14834 A0 deposit critical=power(20%) energy=100
t=14837 A1 gather critical=power(21%) energy=99
t=14852 A0 process critical=power(21%) energy=100
t=14865 A1 gather critical=power(21%) energy=99
t=14891 A0 deposit critical=power(21%) energy=100
t=14912 A0 process critical=power(22%) energy=100
t=14947 A0 deposit critical=power(21%) energy=100
t=15124 A1 noop critical=power(21%) energy=90
t=15142 A1 process critical=power(21%) energy=93
t=15155 A0 gather critical=power(21%) energy=100
t=15177 A1 deposit critical=power(21%) energy=98
t=15182 A0 gather critical=power(22%) energy=100
t=15214 A1 process critical=power(21%) energy=100
t=15234 A0 gather critical=power(21%) energy=99
t=15249 A1 deposit critical=power(21%) energy=100
t=15257 A0 gather critical=thermal(22%) energy=99
t=15270 A1 process critical=thermal(22%) energy=100
t=15311 A1 deposit critical=power(22%) energy=100
t=15333 A1 process critical=thermal(22%) energy=100
t=15378 A1 deposit critical=thermal(21%) energy=100
t=15512 A0 noop critical=thermal(21%) energy=91
t=15530 A0 process critical=thermal(21%) energy=93
t=15546 A1 gather critical=thermal(21%) energy=100
t=15573 A0 deposit critical=thermal(21%) energy=99
t=15592 A1 gather critical=thermal(21%) energy=99
t=15617 A0 process critical=thermal(20%) energy=100
t=15619 A1 gather critical=thermal(20%) energy=98
t=15643 A1 gather critical=thermal(20%) energy=97
t=15666 A0 deposit critical=thermal(20%) energy=100
t=15683 A0 process critical=thermal(20%) energy=100
t=15725 A0 deposit critical=thermal(20%) energy=100
t=15741 A0 process critical=thermal(20%) energy=100
t=15781 A0 deposit critical=thermal(20%) energy=100
t=15881 A1 noop critical=thermal(19%) energy=91
t=15907 A1 process critical=thermal(19%) energy=95
t=15950 A1 deposit critical=thermal(19%) energy=100
t=15961 A1 process critical=thermal(21%) energy=100
t=15975 A0 gather critical=thermal(21%) energy=100
t=16003 A1 deposit critical=thermal(21%) energy=100
t=16015 A0 gather critical=thermal(22%) energy=99
t=16033 A1 process critical=power(22%) energy=100
t=16052 A0 gather critical=power(22%) energy=98
t=16078 A1 deposit critical=power(21%) energy=100
t=16079 A0 gather critical=power(21%) energy=97
t=16083 A1 process critical=power(21%) energy=100
t=16123 A1 deposit critical=power(21%) energy=100
t=16316 A0 noop critical=power(20%) energy=93
t=16347 A0 process critical=power(19%) energy=98
t=16360 A1 gather critical=power(19%) energy=100
t=16390 A0 deposit critical=power(19%) energy=100
t=16409 A1 gather critical=power(19%) energy=100
t=16421 A0 process critical=power(19%) energy=100
t=16426 A1 gather critical=power(19%) energy=99
t=16448 A1 gather critical=power(18%) energy=99
t=16461 A0 deposit critical=power(18%) energy=100
t=16486 A0 process critical=power(18%) energy=100
t=16520 A0 deposit critical=power(18%) energy=100
t=16540 A0 process critical=power(18%) energy=100
t=16585 A0 deposit critical=power(17%) energy=100
t=16727 A1 noop critical=power(16%) energy=90
t=16745 A1 process critical=power(16%) energy=93
t=16799 A0 gather critical=power(16%) energy=100
t=16820 A1 deposit critical=power(16%) energy=100
t=16839 A0 gather critical=power(17%) energy=100
t=16845 A1 process critical=power(17%) energy=100
t=16856 A0 gather critical=power(17%) energy=99
t=16881 A1 deposit critical=power(17%) energy=100
t=16895 A0 gather critical=power(18%) energy=99
t=16911 A1 process critical=power(18%) energy=100
t=16945 A1 deposit critical=power(18%) energy=100
t=16961 A1 process critical=power(18%) energy=100
t=17006 A1 deposit critical=power(18%) energy=100
t=17166 A0 noop critical=power(18%) energy=92
t=17183 A0 process critical=power(18%) energy=95
t=17211 A1 gather critical=power(17%) energy=100
t=17223 A0 deposit critical=power(17%) energy=100
t=17234 A0 process critical=power(18%) energy=100
t=17247 A1 gather critical=power(18%) energy=100
t=17266 A0 deposit critical=power(18%) energy=100
t=17281 A1 gather critical=power(19%) energy=99
t=17304 A0 process critical=power(19%) energy=100
t=17318 A1 gather critical=power(19%) energy=99
t=17338 A0 deposit critical=power(18%) energy=100
t=17365 A0 process critical=power(19%) energy=100
t=17404 A0 deposit critical=power(19%) energy=100
t=17570 A1 noop critical=power(19%) energy=90
t=17594 A1 process critical=power(18%) energy=94
t=17618 A0 gather critical=power(18%) energy=100
t=17633 A1 deposit critical=power(18%) energy=99
t=17659 A0 gather critical=power(19%) energy=100
t=17667 A1 process critical=power(19%) energy=100
t=17684 A0 gather critical=power(19%) energy=99
t=17706 A1 deposit critical=power(18%) energy=100
t=17727 A0 gather critical=power(19%) energy=99
t=17737 A1 process critical=power(19%) energy=100
t=17772 A1 deposit critical=power(19%) energy=100
t=17776 A1 process critical=power(20%) energy=100
t=17816 A1 deposit critical=power(20%) energy=100
t=17972 A0 noop critical=power(19%) energy=90
t=17996 A0 process critical=power(19%) energy=94
