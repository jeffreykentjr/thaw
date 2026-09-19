## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k16/s16_a1 controller=heuristic condition=heuristic_L0_k16 config=level0_1x arm=k16 K=16 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=30.45 cv=1.22 dispatches=591 log_steps=512 deposits(bin)=155
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=8580 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=31 P=13 B=29 (OBS t=2012) I=100.0
t=3600 20% T=26 P=39 B=28 (OBS t=3500) I=100.0
t=5400 30% T=47 P=27 B=39 (OBS t=5501) I=100.0
t=7200 40% T=42 P=39 B=36 (OBS t=7021) I=100.0
t=9000 50% T=42 P=37 B=46 (OBS t=9003) I=100.0
t=10800 60% T=39 P=39 B=43 (OBS t=11000) I=100.0
t=12600 70% T=39 P=40 B=40 (OBS t=12501) I=100.0
t=14400 80% T=49 P=38 B=39 (OBS t=14502) I=100.0
t=16200 90% T=55 P=40 B=36 (OBS t=16018) I=100.0
t=18000 100% T=47 P=39 B=47 (OBS t=18005) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=548 biofilter first <= 25% (controller critical= readout)
t=1139 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-820 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 152t in 3 spans
t=820-1859 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 141t in 2 spans
t=1859-2669 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 135t in 4 spans
t=2669-3651 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 83t in 2 spans
t=3651-4460 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 183t in 4 spans
t=4460-5507 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 147t in 4 spans
t=5507-6417 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 181t in 4 spans
t=6417-7461 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 167t in 4 spans
t=7461-8227 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 73t in 2 spans
t=8227-9043 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 214t in 5 spans
t=9043-9734 A0.C11 Z0>Z3 150t | gather x3 Z3(P)x3 | >Z0 149t | process x3 | deposit x3 | idle 70t in 2 spans
t=9734-10578 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 159t in 5 spans
t=10578-11379 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 95t in 3 spans
t=11379-12206 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 117t in 4 spans
t=12206-13032 A0.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 125t in 3 spans
t=13032-14102 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 82t in 2 spans
t=14102-14998 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 168t in 3 spans
t=14998-16038 A0.C18 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 149t in 4 spans
t=16038-17120 A0.C19 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 198t in 4 spans
t=17120-18000 A0.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x3 | idle 92t in 2 spans
t=0-18000 A0 SUMMARY cycles=20 gathers/trip={3: 1, 4: 19} zone_lanes={'T': 20, 'B/T': 28, 'P': 31} mean_cycle=899t idle=2731t (15.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 79, 'noop': 20, 'process': 79, 'deposit': 78}
t=31-739 A1.C1 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 142t in 3 spans
t=739-1780 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 140t in 3 spans
t=1780-2598 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 147t in 4 spans
t=2598-3388 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 92t in 2 spans
t=3388-4419 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 166t in 4 spans
t=4419-5441 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 145t in 4 spans
t=5441-6321 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 158t in 4 spans
t=6321-7364 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 164t in 3 spans
t=7364-8143 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 129t in 3 spans
t=8143-8928 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 166t in 3 spans
t=8928-9517 A1.C11 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 34t in 1 spans
t=9517-10317 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 46t in 1 spans
t=10317-11086 A1.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 78t in 2 spans
t=11086-11930 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 103t in 2 spans
t=11930-12731 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 98t in 2 spans
t=12731-13571 A1.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 182t in 4 spans
t=13571-14417 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 203t in 5 spans
t=14417-15813 A1.C18 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 90t in 1 spans
t=15813-16792 A1.C19 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 112t in 3 spans
t=16792-17677 A1.C20 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 170t in 4 spans
t=17677-18000 A1.C21 Z0>Z3 150t | gather x3 Z3(P)x3
t=0-18000 A1 SUMMARY cycles=21 gathers/trip={2: 1, 3: 2, 4: 18} zone_lanes={'T': 15, 'B/T': 20, 'P': 45} mean_cycle=856t idle=2565t (14.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 80, 'noop': 20, 'process': 77, 'deposit': 77}

## E. EVENT LOG
t=0 E.1 warn: 11 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17756-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17756 A0 process critical=power(38%) energy=95
t=17790 A0 deposit critical=power(38%) energy=100
t=17798 A0 process critical=power(39%) energy=100
t=17837 A0 deposit critical=power(38%) energy=100
t=17856 A0 process critical=power(39%) energy=100
t=17897 A1 gather critical=power(39%) energy=100
t=17916 A0 deposit critical=power(39%) energy=100
t=17924 A1 gather critical=power(40%) energy=100
t=17950 A0 process critical=power(40%) energy=100
t=17965 A1 gather critical=power(40%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=50 {'move_to': 2, 'gather': 15, 'noop': 4, 'process': 15, 'deposit': 14} bin_action_starts=39 | per-agent A0:26 A1:24
t=1800-3600 log_steps=52 {'deposit': 16, 'gather': 16, 'noop': 4, 'process': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=3600-5400 log_steps=49 {'deposit': 14, 'gather': 16, 'noop': 4, 'process': 15} bin_action_starts=38 | per-agent A0:24 A1:25
t=5400-7200 log_steps=46 {'deposit': 13, 'process': 13, 'gather': 16, 'noop': 4} bin_action_starts=37 | per-agent A0:22 A1:24
t=7200-9000 log_steps=61 {'deposit': 21, 'process': 20, 'gather': 16, 'noop': 4} bin_action_starts=45 | per-agent A0:32 A1:29
t=9000-10800 log_steps=50 {'deposit': 14, 'gather': 19, 'noop': 4, 'process': 13} bin_action_starts=42 | per-agent A0:26 A1:24
t=10800-12600 log_steps=59 {'noop': 5, 'gather': 18, 'process': 18, 'deposit': 18} bin_action_starts=45 | per-agent A0:28 A1:31
t=12600-14400 log_steps=56 {'process': 18, 'deposit': 18, 'noop': 4, 'gather': 16} bin_action_starts=42 | per-agent A0:26 A1:30
t=14400-16200 log_steps=39 {'noop': 3, 'process': 12, 'deposit': 12, 'gather': 12} bin_action_starts=31 | per-agent A0:22 A1:17
t=16200-18000 log_steps=50 {'gather': 15, 'noop': 4, 'process': 16, 'deposit': 15} bin_action_starts=37 | per-agent A0:25 A1:25
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 2000:1 3000:1 4000:2 6000:1 7000:1 8000:2 10000:1 11000:1 12000:4 13000:1 14000:2 15000:1 16000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 24/159

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=11 A1 move_to critical=thermal(20%) energy=100
t=171 A0 gather critical=thermal(19%) energy=100
t=185 A1 gather critical=thermal(19%) energy=100
t=205 A0 gather critical=thermal(19%) energy=99
t=221 A1 gather critical=thermal(19%) energy=99
t=230 A0 gather critical=thermal(19%) energy=98
t=251 A1 gather critical=thermal(19%) energy=98
t=252 A0 gather critical=thermal(19%) energy=97
t=476 A1 noop critical=thermal(18%) energy=93
t=487 A1 process critical=thermal(18%) energy=95
t=510 A0 noop critical=thermal(18%) energy=92
t=514 A0 process critical=thermal(18%) energy=93
t=530 A1 deposit critical=thermal(18%) energy=100
t=548 A1 process critical=biofilter(19%) energy=100
t=579 A0 deposit critical=biofilter(19%) energy=100
t=593 A1 deposit critical=biofilter(19%) energy=100
t=611 A0 process critical=biofilter(19%) energy=100
t=618 A1 process critical=biofilter(19%) energy=100
t=655 A0 deposit critical=biofilter(19%) energy=100
t=668 A1 deposit critical=biofilter(19%) energy=100
t=692 A0 process critical=biofilter(19%) energy=100
t=740 A0 deposit critical=biofilter(19%) energy=100
t=756 A0 process critical=biofilter(19%) energy=100
t=792 A0 deposit critical=biofilter(19%) energy=100
t=991 A1 gather critical=biofilter(18%) energy=100
t=1012 A1 gather critical=biofilter(18%) energy=99
t=1049 A1 gather critical=biofilter(18%) energy=99
t=1078 A0 gather critical=biofilter(18%) energy=100
t=1090 A1 gather critical=biofilter(18%) energy=98
t=1098 A0 gather critical=biofilter(18%) energy=99
t=1139 A0 gather critical=power(18%) energy=99
t=1158 A0 gather critical=power(18%) energy=98
t=1467 A1 noop critical=power(16%) energy=90
t=1484 A1 process critical=power(16%) energy=93
t=1522 A1 deposit critical=power(16%) energy=98
t=1529 A0 noop critical=power(16%) energy=91
t=1530 A1 process critical=power(16%) energy=99
t=1542 A0 process critical=power(16%) energy=93
t=1576 A1 deposit critical=power(15%) energy=100
t=1600 A0 deposit critical=power(15%) energy=100
t=1619 A1 process critical=power(15%) energy=100
t=1637 A0 process critical=power(15%) energy=100
t=1661 A1 deposit critical=power(15%) energy=100
t=1678 A1 process critical=power(15%) energy=100
t=1711 A0 deposit critical=power(14%) energy=100
t=1733 A1 deposit critical=power(14%) energy=100
t=1743 A0 process critical=power(14%) energy=100
t=1781 A0 deposit critical=power(14%) energy=100
t=1790 A0 process critical=power(14%) energy=100
t=1825 A0 deposit critical=power(14%) energy=100
t=1951 A1 gather critical=power(13%) energy=100
t=1967 A1 gather critical=power(13%) energy=100
t=1989 A1 gather critical=power(13%) energy=99
t=2012 A1 gather critical=power(13%) energy=99
t=2035 A0 gather critical=power(12%) energy=100
t=2082 A0 gather critical=power(12%) energy=100
t=2110 A0 gather critical=power(12%) energy=99
t=2134 A0 gather critical=power(12%) energy=99
t=2295 A1 noop critical=power(11%) energy=91
t=2320 A1 process critical=power(11%) energy=95
t=2356 A1 deposit critical=power(11%) energy=100
t=2380 A0 noop critical=power(13%) energy=90
t=2394 A1 process critical=power(13%) energy=100
t=2408 A0 process critical=power(13%) energy=94
t=2425 A1 deposit critical=power(13%) energy=100
t=2440 A1 process critical=power(16%) energy=100
t=2453 A0 deposit critical=power(16%) energy=100
t=2466 A0 process critical=power(19%) energy=100
t=2494 A1 deposit critical=power(19%) energy=100
t=2507 A1 process critical=power(22%) energy=100
t=2525 A0 deposit critical=power(21%) energy=100
t=2550 A0 process critical=power(24%) energy=100
t=2575 A1 deposit critical=power(24%) energy=100
t=2588 A0 deposit critical=power(27%) energy=100
t=2594 A0 process critical=biofilter(28%) energy=100
t=2630 A0 deposit critical=biofilter(27%) energy=100
t=2769 A1 gather critical=biofilter(27%) energy=100
t=2786 A1 gather critical=biofilter(27%) energy=100
t=2814 A1 gather critical=biofilter(27%) energy=99
t=2856 A1 gather critical=biofilter(27%) energy=99
t=2927 A0 gather critical=biofilter(27%) energy=100
t=2953 A0 gather critical=biofilter(27%) energy=99
t=2969 A0 gather critical=biofilter(27%) energy=99
t=3002 A0 gather critical=biofilter(27%) energy=98
t=3112 A1 noop critical=biofilter(27%) energy=92
t=3129 A1 process critical=biofilter(27%) energy=95
t=3178 A1 deposit critical=biofilter(27%) energy=100
t=3197 A1 process critical=biofilter(26%) energy=100
t=3254 A1 deposit critical=biofilter(26%) energy=100
t=3281 A1 process critical=biofilter(26%) energy=100
t=3312 A1 deposit critical=biofilter(26%) energy=100
t=3324 A1 process critical=biofilter(26%) energy=100
t=3360 A1 deposit critical=biofilter(26%) energy=100
t=3389 A0 noop critical=biofilter(26%) energy=91
t=3406 A0 process critical=biofilter(26%) energy=94
t=3439 A0 deposit critical=biofilter(26%) energy=98
t=3464 A0 process critical=thermal(26%) energy=100
t=3500 A0 deposit critical=thermal(26%) energy=100
t=3511 A0 process critical=thermal(26%) energy=100
t=3573 A0 deposit critical=thermal(26%) energy=100
t=3596 A0 process critical=thermal(26%) energy=100
t=3630 A0 deposit critical=thermal(25%) energy=100
t=3657 A1 gather critical=thermal(25%) energy=100
t=3674 A1 gather critical=thermal(25%) energy=99
t=3692 A1 gather critical=thermal(25%) energy=99
t=3716 A1 gather critical=thermal(25%) energy=98
t=3798 A0 gather critical=thermal(25%) energy=100
t=3819 A0 gather critical=thermal(25%) energy=99
t=3854 A0 gather critical=thermal(25%) energy=98
t=3872 A0 gather critical=thermal(24%) energy=97
t=4103 A1 noop critical=thermal(24%) energy=93
t=4117 A0 noop critical=thermal(24%) energy=92
t=4144 A1 process critical=thermal(23%) energy=99
t=4157 A0 process critical=thermal(23%) energy=98
t=4175 A1 deposit critical=thermal(23%) energy=100
t=4184 A1 process critical=thermal(26%) energy=100
t=4196 A0 deposit critical=thermal(26%) energy=100
t=4207 A0 process critical=thermal(28%) energy=100
t=4216 A1 deposit critical=thermal(28%) energy=100
t=4251 A1 process critical=thermal(31%) energy=100
t=4255 A0 deposit critical=thermal(31%) energy=100
t=4275 A0 process critical=thermal(32%) energy=100
t=4304 A1 deposit critical=thermal(32%) energy=100
t=4327 A1 process critical=biofilter(33%) energy=100
t=4348 A0 deposit critical=biofilter(33%) energy=100
t=4360 A0 process critical=biofilter(32%) energy=100
t=4372 A1 deposit critical=biofilter(32%) energy=100
t=4428 A0 deposit critical=biofilter(32%) energy=100
t=4676 A1 gather critical=biofilter(32%) energy=100
t=4696 A1 gather critical=biofilter(32%) energy=99
t=4733 A0 gather critical=biofilter(32%) energy=100
t=4743 A1 gather critical=biofilter(32%) energy=99
t=4766 A0 gather critical=power(32%) energy=99
t=4778 A1 gather critical=power(32%) energy=98
t=4796 A0 gather critical=power(32%) energy=99
t=4825 A0 gather critical=power(31%) energy=98
t=5148 A1 noop critical=power(29%) energy=90
t=5156 A1 process critical=power(29%) energy=91
t=5191 A1 deposit critical=power(29%) energy=96
t=5207 A0 noop critical=power(29%) energy=91
t=5223 A1 process critical=power(29%) energy=100
t=5247 A0 process critical=power(29%) energy=97
t=5269 A1 deposit critical=power(29%) energy=100
t=5291 A1 process critical=power(28%) energy=100
t=5292 A0 deposit critical=power(28%) energy=100
t=5310 A0 process critical=power(28%) energy=100
t=5333 A1 deposit critical=power(28%) energy=100
t=5350 A1 process critical=power(28%) energy=100
t=5371 A0 deposit critical=power(28%) energy=100
t=5372 A0 process critical=power(28%) energy=100
t=5401 A1 deposit critical=power(28%) energy=100
t=5436 A0 deposit critical=power(28%) energy=100
t=5444 A0 process critical=power(28%) energy=100
t=5477 A0 deposit critical=power(27%) energy=100
t=5637 A1 gather critical=power(26%) energy=100
t=5655 A1 gather critical=power(26%) energy=100
t=5674 A1 gather critical=power(26%) energy=99
t=5698 A0 gather critical=power(26%) energy=100
t=5712 A1 gather critical=power(26%) energy=99
t=5728 A0 gather critical=power(26%) energy=100
t=5794 A0 gather critical=power(25%) energy=99
t=5824 A0 gather critical=power(25%) energy=99
t=6002 A1 noop critical=power(24%) energy=91
t=6029 A1 process critical=power(24%) energy=94
t=6066 A1 deposit critical=power(24%) energy=99
t=6073 A0 noop critical=power(27%) energy=91
t=6080 A1 process critical=power(27%) energy=100
t=6096 A0 process critical=power(27%) energy=94
t=6120 A1 deposit critical=power(26%) energy=100
t=6155 A1 process critical=power(29%) energy=100
t=6172 A0 deposit critical=power(29%) energy=100
t=6199 A0 process critical=power(32%) energy=100
t=6205 A1 deposit critical=power(32%) energy=100
t=6224 A1 process critical=power(35%) energy=100
t=6251 A0 deposit critical=power(35%) energy=100
t=6263 A0 process critical=biofilter(37%) energy=100
t=6281 A1 deposit critical=biofilter(37%) energy=100
t=6333 A0 deposit critical=biofilter(37%) energy=100
t=6341 A0 process critical=biofilter(37%) energy=100
t=6373 A0 deposit critical=biofilter(37%) energy=100
t=6573 A1 gather critical=biofilter(37%) energy=100
t=6596 A1 gather critical=biofilter(37%) energy=99
t=6612 A1 gather critical=biofilter(37%) energy=99
t=6630 A1 gather critical=biofilter(37%) energy=98
t=6672 A0 gather critical=biofilter(36%) energy=100
t=6703 A0 gather critical=biofilter(36%) energy=99
t=6721 A0 gather critical=biofilter(36%) energy=99
t=6739 A0 gather critical=biofilter(36%) energy=98
t=7021 A1 noop critical=biofilter(36%) energy=93
t=7043 A1 process critical=biofilter(36%) energy=96
t=7079 A1 deposit critical=biofilter(36%) energy=100
t=7108 A1 process critical=biofilter(38%) energy=100
t=7138 A0 noop critical=biofilter(38%) energy=94
t=7142 A1 deposit critical=biofilter(38%) energy=100
t=7154 A0 process critical=power(38%) energy=96
t=7155 A1 process critical=power(38%) energy=100
t=7202 A0 deposit critical=power(38%) energy=100
t=7221 A1 deposit critical=power(38%) energy=100
t=7250 A0 process critical=power(37%) energy=100
t=7258 A1 process critical=power(37%) energy=100
t=7286 A0 deposit critical=power(37%) energy=100
t=7310 A0 process critical=power(37%) energy=100
t=7325 A1 deposit critical=power(37%) energy=100
t=7374 A0 deposit critical=power(37%) energy=100
t=7386 A0 process critical=power(37%) energy=100
t=7437 A0 deposit critical=power(36%) energy=100
t=7544 A1 gather critical=power(36%) energy=100
t=7562 A1 gather critical=power(35%) energy=100
t=7588 A1 gather critical=power(35%) energy=99
t=7605 A1 gather critical=power(35%) energy=99
t=7633 A0 gather critical=power(35%) energy=100
t=7652 A0 gather critical=power(35%) energy=100
t=7677 A0 gather critical=power(35%) energy=99
t=7694 A0 gather critical=power(35%) energy=99
t=7849 A1 noop critical=power(34%) energy=90
t=7861 A1 process critical=power(34%) energy=92
t=7894 A1 deposit critical=power(33%) energy=96
t=7928 A1 process critical=power(36%) energy=100
t=7955 A0 noop critical=power(36%) energy=91
t=7972 A0 process critical=power(36%) energy=93
t=7977 A1 deposit critical=power(36%) energy=100
t=7996 A1 process critical=power(37%) energy=100
t=8022 A0 deposit critical=power(37%) energy=100
t=8048 A0 process critical=power(38%) energy=100
t=8068 A1 deposit critical=power(37%) energy=100
t=8080 A1 process critical=thermal(38%) energy=100
t=8095 A0 deposit critical=thermal(38%) energy=100
t=8105 A0 process critical=thermal(38%) energy=100
t=8120 A1 deposit critical=thermal(38%) energy=100
t=8141 A0 deposit critical=thermal(37%) energy=100
t=8154 A0 process critical=thermal(37%) energy=100
t=8194 A0 deposit critical=thermal(37%) energy=100
t=8286 A1 gather critical=thermal(37%) energy=100
t=8310 A1 gather critical=thermal(37%) energy=99
t=8336 A1 gather critical=thermal(37%) energy=98
t=8358 A1 gather critical=thermal(37%) energy=97
t=8382 A0 gather critical=thermal(37%) energy=100
t=8405 A0 gather critical=thermal(36%) energy=99
t=8425 A0 gather critical=thermal(36%) energy=98
t=8449 A0 gather critical=thermal(36%) energy=97
t=8600 A1 noop critical=thermal(36%) energy=92
t=8610 A1 process critical=thermal(36%) energy=93
t=8663 A1 deposit critical=thermal(36%) energy=100
t=8689 A0 noop critical=thermal(37%) energy=93
t=8720 A1 process critical=thermal(37%) energy=100
t=8730 A0 process critical=thermal(37%) energy=99
t=8758 A1 deposit critical=thermal(37%) energy=100
t=8762 A1 process critical=power(38%) energy=100
t=8772 A0 deposit critical=power(38%) energy=100
t=8797 A0 process critical=power(38%) energy=100
t=8822 A1 deposit critical=power(38%) energy=100
t=8847 A1 process critical=power(38%) energy=100
t=8856 A0 deposit critical=power(38%) energy=100
t=8879 A0 process critical=power(37%) energy=100
t=8898 A1 deposit critical=power(37%) energy=100
t=8929 A0 deposit critical=power(37%) energy=100
t=8958 A0 process critical=power(37%) energy=100
t=9003 A0 deposit critical=power(37%) energy=100
t=9107 A1 gather critical=power(36%) energy=100
t=9123 A1 gather critical=power(36%) energy=100
t=9216 A0 gather critical=power(35%) energy=100
t=9239 A0 gather critical=power(35%) energy=100
t=9262 A0 gather critical=power(35%) energy=99
t=9369 A1 noop critical=power(34%) energy=92
t=9384 A1 process critical=power(34%) energy=94
t=9416 A1 deposit critical=power(34%) energy=98
t=9433 A1 process critical=power(37%) energy=100
t=9465 A1 deposit critical=power(37%) energy=100
t=9517 A0 noop critical=power(37%) energy=92
t=9536 A0 process critical=power(37%) energy=95
t=9571 A0 deposit critical=power(37%) energy=100
t=9584 A0 process critical=power(38%) energy=100
t=9627 A0 deposit critical=power(38%) energy=100
t=9640 A0 process critical=power(39%) energy=100
t=9690 A1 gather critical=power(38%) energy=100
t=9699 A0 deposit critical=power(38%) energy=100
t=9733 A1 gather critical=power(39%) energy=100
t=9752 A1 gather critical=power(39%) energy=99
t=9794 A1 gather critical=power(39%) energy=99
t=9921 A0 gather critical=power(38%) energy=100
t=9938 A0 gather critical=power(38%) energy=100
t=9977 A0 gather critical=power(38%) energy=99
t=9994 A0 gather critical=power(38%) energy=99
t=10066 A1 noop critical=power(37%) energy=92
t=10083 A1 process critical=power(37%) energy=95
t=10117 A1 deposit critical=power(37%) energy=99
t=10125 A1 process critical=power(38%) energy=100
t=10165 A1 deposit critical=power(37%) energy=100
t=10177 A1 process critical=power(38%) energy=100
t=10220 A1 deposit critical=power(38%) energy=100
t=10221 A1 process critical=thermal(39%) energy=100
t=10253 A1 deposit critical=thermal(39%) energy=100
t=10279 A0 noop critical=thermal(38%) energy=93
t=10310 A0 process critical=thermal(38%) energy=98
t=10357 A0 deposit critical=thermal(38%) energy=100
t=10374 A0 process critical=thermal(38%) energy=100
t=10419 A0 deposit critical=thermal(38%) energy=100
t=10432 A0 process critical=thermal(38%) energy=100
t=10463 A1 gather critical=thermal(38%) energy=100
t=10475 A0 deposit critical=thermal(38%) energy=100
t=10489 A0 process critical=thermal(38%) energy=100
t=10507 A1 gather critical=thermal(38%) energy=99
t=10526 A0 deposit critical=thermal(38%) energy=100
t=10539 A1 gather critical=thermal(37%) energy=98
t=10582 A1 gather critical=thermal(37%) energy=97
t=10748 A0 gather critical=thermal(37%) energy=100
t=10793 A0 gather critical=thermal(37%) energy=99
t=10810 A1 noop critical=thermal(36%) energy=92
t=10832 A0 gather critical=thermal(36%) energy=98
t=10848 A1 process critical=thermal(36%) energy=97
t=10871 A0 gather critical=thermal(36%) energy=97
t=10894 A1 deposit critical=thermal(36%) energy=100
t=10918 A1 process critical=thermal(38%) energy=100
t=10951 A1 deposit critical=thermal(38%) energy=100
t=10969 A1 process critical=thermal(39%) energy=100
t=11000 A1 deposit critical=thermal(39%) energy=100
t=11014 A1 process critical=power(39%) energy=100
t=11051 A1 deposit critical=power(39%) energy=100
t=11109 A0 noop critical=power(39%) energy=91
t=11124 A0 process critical=power(39%) energy=93
t=11161 A0 deposit critical=power(38%) energy=98
t=11182 A0 process critical=power(38%) energy=100
t=11234 A0 deposit critical=power(38%) energy=100
t=11238 A0 process critical=power(38%) energy=100
t=11270 A1 gather critical=power(38%) energy=100
t=11280 A0 deposit critical=power(38%) energy=100
t=11288 A0 process critical=power(38%) energy=100
t=11324 A1 gather critical=power(37%) energy=100
t=11339 A0 deposit critical=power(37%) energy=100
t=11350 A1 gather critical=power(37%) energy=99
t=11374 A1 gather critical=power(37%) energy=99
t=11554 A0 gather critical=power(36%) energy=100
t=11575 A0 gather critical=power(36%) energy=100
t=11618 A0 gather critical=power(36%) energy=99
t=11639 A1 noop critical=power(35%) energy=91
t=11663 A0 gather critical=power(35%) energy=99
t=11699 A1 process critical=power(35%) energy=99
t=11732 A1 deposit critical=power(35%) energy=100
t=11740 A1 process critical=power(38%) energy=100
t=11774 A1 deposit critical=power(38%) energy=100
t=11784 A1 process critical=power(39%) energy=100
t=11816 A1 deposit critical=power(38%) energy=100
t=11837 A1 process critical=power(39%) energy=100
t=11889 A1 deposit critical=power(39%) energy=100
t=11938 A0 noop critical=power(40%) energy=91
t=11970 A0 process critical=power(39%) energy=95
t=12003 A0 deposit critical=power(39%) energy=100
t=12027 A0 process critical=power(40%) energy=100
t=12072 A0 deposit critical=power(40%) energy=100
t=12085 A0 process critical=thermal(41%) energy=100
t=12102 A1 gather critical=power(41%) energy=100
t=12116 A0 deposit critical=power(40%) energy=100
t=12126 A0 process critical=thermal(41%) energy=100
t=12139 A1 gather critical=thermal(40%) energy=100
t=12158 A0 deposit critical=thermal(40%) energy=100
t=12169 A1 gather critical=thermal(40%) energy=99
t=12192 A1 gather critical=thermal(40%) energy=99
t=12366 A0 gather critical=thermal(40%) energy=100
t=12404 A0 gather critical=thermal(39%) energy=99
t=12437 A1 noop critical=thermal(39%) energy=90
t=12438 A0 gather critical=thermal(39%) energy=98
t=12454 A1 process critical=thermal(39%) energy=93
t=12473 A0 gather critical=thermal(39%) energy=97
t=12501 A1 deposit critical=thermal(39%) energy=99
t=12557 A1 process critical=thermal(39%) energy=100
t=12596 A1 deposit critical=thermal(39%) energy=100
t=12612 A1 process critical=thermal(39%) energy=100
t=12643 A1 deposit critical=thermal(39%) energy=100
t=12658 A1 process critical=thermal(39%) energy=100
t=12708 A1 deposit critical=thermal(38%) energy=100
t=12745 A0 noop critical=thermal(38%) energy=93
t=12761 A0 process critical=thermal(38%) energy=96
t=12794 A0 deposit critical=thermal(38%) energy=100
t=12797 A0 process critical=thermal(39%) energy=100
t=12845 A0 deposit critical=thermal(39%) energy=100
t=12859 A0 process critical=thermal(40%) energy=100
t=12878 A1 gather critical=thermal(40%) energy=100
t=12890 A0 deposit critical=thermal(40%) energy=100
t=12916 A0 process critical=biofilter(40%) energy=100
t=12924 A1 gather critical=biofilter(40%) energy=99
t=12961 A0 deposit critical=biofilter(40%) energy=100
t=12989 A1 gather critical=biofilter(40%) energy=98
t=13013 A1 gather critical=biofilter(40%) energy=97
t=13236 A1 noop critical=biofilter(39%) energy=91
t=13249 A1 process critical=biofilter(39%) energy=92
t=13301 A1 deposit critical=biofilter(39%) energy=100
t=13315 A0 gather critical=biofilter(39%) energy=100
t=13341 A1 process critical=power(39%) energy=100
t=13357 A0 gather critical=power(39%) energy=99
t=13382 A1 deposit critical=power(39%) energy=100
t=13395 A0 gather critical=power(39%) energy=99
t=13411 A1 process critical=power(39%) energy=100
t=13442 A0 gather critical=power(38%) energy=98
t=13468 A1 deposit critical=power(38%) energy=100
t=13491 A1 process critical=power(38%) energy=100
t=13525 A1 deposit critical=power(38%) energy=100
t=13742 A1 gather critical=power(36%) energy=100
t=13770 A1 gather critical=power(36%) energy=100
t=13787 A1 gather critical=power(36%) energy=99
t=13809 A1 gather critical=power(36%) energy=99
t=13835 A0 noop critical=power(36%) energy=91
t=13854 A0 process critical=power(36%) energy=94
t=13891 A0 deposit critical=power(36%) energy=99
t=13892 A0 process critical=power(36%) energy=99
t=13947 A0 deposit critical=power(35%) energy=100
t=13959 A0 process critical=power(35%) energy=100
t=13992 A0 deposit critical=power(35%) energy=100
t=14007 A0 process critical=power(35%) energy=100
t=14053 A0 deposit critical=power(35%) energy=100
t=14074 A1 noop critical=power(34%) energy=91
t=14109 A1 process critical=power(34%) energy=96
t=14149 A1 deposit critical=power(34%) energy=100
t=14169 A1 process critical=power(37%) energy=100
t=14206 A1 deposit critical=power(37%) energy=100
t=14226 A1 process critical=power(38%) energy=100
t=14273 A0 gather critical=power(37%) energy=100
t=14291 A1 deposit critical=power(37%) energy=100
t=14324 A0 gather critical=power(38%) energy=100
t=14325 A1 process critical=power(38%) energy=100
t=14341 A0 gather critical=power(38%) energy=99
t=14367 A1 deposit critical=power(38%) energy=100
t=14381 A0 gather critical=power(39%) energy=99
t=14648 A0 noop critical=power(37%) energy=91
t=14668 A0 process critical=power(37%) energy=93
t=14702 A0 deposit critical=power(37%) energy=98
t=14720 A0 process critical=power(37%) energy=100
t=14769 A1 gather critical=power(37%) energy=87
t=14782 A0 deposit critical=power(37%) energy=100
t=14806 A0 process critical=power(38%) energy=100
t=14813 A1 gather critical=power(38%) energy=87
t=14838 A1 gather critical=power(38%) energy=86
t=14869 A0 deposit critical=power(38%) energy=100
t=14891 A1 gather critical=biofilter(38%) energy=86
t=14920 A0 process critical=power(38%) energy=100
t=14951 A0 deposit critical=power(38%) energy=100
t=15258 A0 gather critical=power(37%) energy=100
t=15290 A0 gather critical=power(37%) energy=99
t=15308 A0 gather critical=power(37%) energy=99
t=15344 A0 gather critical=power(37%) energy=98
t=15524 A1 noop critical=power(36%) energy=91
t=15544 A1 process critical=power(35%) energy=94
t=15577 A1 deposit critical=power(35%) energy=98
t=15597 A1 process critical=power(37%) energy=100
t=15632 A1 deposit critical=power(37%) energy=100
t=15638 A1 process critical=biofilter(37%) energy=100
t=15669 A1 deposit critical=biofilter(37%) energy=100
t=15673 A1 process critical=biofilter(37%) energy=100
t=15725 A0 noop critical=biofilter(37%) energy=91
t=15764 A1 deposit critical=biofilter(37%) energy=100
t=15779 A0 process critical=biofilter(37%) energy=99
t=15814 A0 deposit critical=biofilter(37%) energy=100
t=15844 A0 process critical=biofilter(37%) energy=100
t=15879 A0 deposit critical=biofilter(37%) energy=100
t=15900 A0 process critical=biofilter(37%) energy=100
t=15949 A0 deposit critical=biofilter(37%) energy=100
t=15964 A0 process critical=biofilter(36%) energy=100
t=15996 A0 deposit critical=biofilter(36%) energy=100
t=16063 A1 gather critical=biofilter(36%) energy=100
t=16084 A1 gather critical=biofilter(36%) energy=99
t=16108 A1 gather critical=biofilter(36%) energy=99
t=16126 A1 gather critical=biofilter(36%) energy=98
t=16302 A0 gather critical=biofilter(36%) energy=100
t=16335 A0 gather critical=biofilter(36%) energy=99
t=16359 A0 gather critical=biofilter(36%) energy=99
t=16386 A0 gather critical=biofilter(36%) energy=98
t=16506 A1 noop critical=biofilter(36%) energy=92
t=16519 A1 process critical=biofilter(36%) energy=94
t=16551 A1 deposit critical=biofilter(35%) energy=98
t=16570 A1 process critical=power(37%) energy=100
t=16612 A1 deposit critical=power(37%) energy=100
t=16633 A1 process critical=power(37%) energy=100
t=16687 A1 deposit critical=power(36%) energy=100
t=16707 A1 process critical=power(36%) energy=100
t=16741 A1 deposit critical=power(36%) energy=100
t=16759 A0 noop critical=power(36%) energy=91
t=16782 A0 process critical=power(36%) energy=94
t=16833 A0 deposit critical=power(35%) energy=100
t=16860 A0 process critical=power(35%) energy=100
t=16915 A0 deposit critical=power(35%) energy=100
t=16940 A0 process critical=power(35%) energy=100
t=16968 A1 gather critical=power(35%) energy=100
t=16997 A0 deposit critical=power(34%) energy=100
t=17018 A1 gather critical=power(34%) energy=100
t=17036 A0 process critical=power(34%) energy=100
t=17059 A1 gather critical=power(34%) energy=99
t=17076 A0 deposit critical=power(34%) energy=100
t=17080 A1 gather critical=power(34%) energy=99
t=17309 A0 gather critical=power(33%) energy=100
t=17344 A1 noop critical=power(32%) energy=91
t=17362 A0 gather critical=power(32%) energy=100
t=17396 A1 process critical=power(32%) energy=98
t=17411 A0 gather critical=power(32%) energy=99
t=17439 A1 deposit critical=power(32%) energy=100
t=17452 A0 gather critical=power(35%) energy=99
t=17472 A1 process critical=power(35%) energy=100
t=17526 A1 deposit critical=power(34%) energy=100
t=17546 A1 process critical=power(37%) energy=100
t=17580 A1 deposit critical=power(37%) energy=100
t=17599 A1 process critical=power(38%) energy=100
t=17634 A1 deposit critical=power(38%) energy=100
t=17738 A0 noop critical=power(38%) energy=93
t=17756 A0 process critical=power(38%) energy=95
t=17790 A0 deposit critical=power(38%) energy=100
t=17798 A0 process critical=power(39%) energy=100
t=17837 A0 deposit critical=power(38%) energy=100
t=17856 A0 process critical=power(39%) energy=100
t=17897 A1 gather critical=power(39%) energy=100
t=17916 A0 deposit critical=power(39%) energy=100
t=17924 A1 gather critical=power(40%) energy=100
t=17950 A0 process critical=power(40%) energy=100
t=17965 A1 gather critical=power(40%) energy=99
