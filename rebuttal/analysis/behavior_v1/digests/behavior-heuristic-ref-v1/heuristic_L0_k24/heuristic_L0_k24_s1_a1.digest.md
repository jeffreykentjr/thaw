## H. HEADER
t=0-18000 unit_id=behavior-heuristic-ref-v1/heuristic_L0_k24/s1_a1 controller=heuristic condition=heuristic_L0_k24 config=level0_1x arm=k24 K=24 jitter_cv=0.0 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=38.66 cv=1.54 dispatches=466 log_steps=404 deposits(bin)=120
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=6989 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=17 (OBS t=2005) I=100.0
t=3600 20% T=45 P=21 B=14 (OBS t=3505) I=100.0
t=5400 30% T=37 P=15 B=26 (OBS t=5509) I=100.0
t=7200 40% T=32 P=30 B=24 (OBS t=7009) I=100.0
t=9000 50% T=24 P=33 B=36 (OBS t=9001) I=100.0
t=10800 60% T=27 P=31 B=33 (OBS t=11017) I=100.0
t=12600 70% T=29 P=28 B=30 (OBS t=12505) I=100.0
t=14400 80% T=30 P=21 B=27 (OBS t=14521) I=100.0
t=16200 90% T=24 P=23 B=30 (OBS t=16009) I=100.0
t=18000 100% T=16 P=21 B=37 (OBS t=18001) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=769 biofilter first <= 25% (controller critical= readout)
t=1345 power first <= 25% (controller critical= readout)
t=2377 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1077 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 288t in 5 spans
t=1077-2445 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 264t in 4 spans
t=2445-3549 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=3549-4893 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 264t in 4 spans
t=4893-5997 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=5997-7341 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 264t in 4 spans
t=7341-8445 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=8445-9477 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 4 spans
t=9477-10581 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=10581-11613 A0.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 4 spans
t=11613-12717 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=12717-13749 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 4 spans
t=13749-14853 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=14853-16197 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 264t in 4 spans
t=16197-17301 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=17301-18001 A0.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x1
t=0-18000 A0 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'T': 20, 'B/T': 16, 'P': 28} mean_cycle=1124t idle=3984t (22.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 64, 'noop': 16, 'process': 61, 'deposit': 60}
t=45-1125 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 312t in 5 spans
t=1125-2493 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 264t in 4 spans
t=2493-3597 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=3597-4941 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 264t in 4 spans
t=4941-6045 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=6045-7389 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 264t in 4 spans
t=7389-8493 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=8493-9525 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 4 spans
t=9525-10629 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=10629-11661 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 4 spans
t=11661-12765 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=12765-13797 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 264t in 4 spans
t=13797-14901 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=14901-16245 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 264t in 4 spans
t=16245-17349 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 264t in 4 spans
t=17349-18001 A1.C16 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x1
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'T': 20, 'B/T': 16, 'P': 28} mean_cycle=1122t idle=4033t (22.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 64, 'noop': 16, 'process': 61, 'deposit': 60}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18001 E.2 end of metrics log outcome=win
t=17497-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17497 A1 gather critical=thermal(18%) energy=88
t=17521 A0 gather critical=thermal(18%) energy=87
t=17545 A1 gather critical=thermal(18%) energy=88
t=17569 A0 gather critical=thermal(18%) energy=86
t=17593 A1 gather critical=thermal(18%) energy=87
t=17641 A1 gather critical=thermal(18%) energy=86
t=17905 A0 noop critical=thermal(17%) energy=92
t=17929 A0 process critical=thermal(17%) energy=96
t=17953 A1 noop critical=thermal(17%) energy=92
t=17977 A1 process critical=thermal(17%) energy=96

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=44 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 8} bin_action_starts=30 | per-agent A0:22 A1:22
t=3600-5400 log_steps=34 {'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=30 | per-agent A0:17 A1:17
t=5400-7200 log_steps=38 {'noop': 4, 'process': 14, 'deposit': 12, 'gather': 8} bin_action_starts=26 | per-agent A0:19 A1:19
t=7200-9000 log_steps=40 {'deposit': 12, 'process': 10, 'gather': 16, 'noop': 2} bin_action_starts=34 | per-agent A0:20 A1:20
t=9000-10800 log_steps=47 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 11} bin_action_starts=33 | per-agent A0:24 A1:23
t=10800-12600 log_steps=44 {'gather': 13, 'noop': 4, 'process': 14, 'deposit': 13} bin_action_starts=33 | per-agent A0:22 A1:22
t=12600-14400 log_steps=39 {'process': 10, 'deposit': 11, 'gather': 16, 'noop': 2} bin_action_starts=34 | per-agent A0:19 A1:20
t=14400-16200 log_steps=43 {'noop': 4, 'process': 16, 'deposit': 15, 'gather': 8} bin_action_starts=29 | per-agent A0:22 A1:21
t=16200-18000 log_steps=39 {'deposit': 9, 'gather': 16, 'noop': 4, 'process': 10} bin_action_starts=33 | per-agent A0:19 A1:20
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:1 3000:1 4000:1 5000:1 7000:1 8000:1 9000:1 10000:1 11000:1 12000:1 13000:1 14000:3 15000:1 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 8/128

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=25 A1 move_to critical=thermal(20%) energy=100
t=169 A0 gather critical=thermal(19%) energy=88
t=193 A1 gather critical=thermal(19%) energy=88
t=217 A0 gather critical=thermal(19%) energy=88
t=241 A1 gather critical=thermal(19%) energy=88
t=265 A0 gather critical=thermal(19%) energy=87
t=289 A1 gather critical=thermal(19%) energy=87
t=313 A0 gather critical=thermal(19%) energy=86
t=337 A1 gather critical=thermal(19%) energy=86
t=649 A0 noop critical=thermal(18%) energy=92
t=673 A1 noop critical=thermal(17%) energy=92
t=697 A0 process critical=thermal(17%) energy=99
t=721 A1 process critical=thermal(17%) energy=99
t=745 A0 deposit critical=thermal(17%) energy=100
t=769 A0 process critical=biofilter(19%) energy=100
t=793 A1 deposit critical=biofilter(19%) energy=100
t=817 A1 process critical=biofilter(19%) energy=100
t=841 A0 deposit critical=biofilter(19%) energy=100
t=865 A0 process critical=biofilter(19%) energy=100
t=889 A1 deposit critical=biofilter(18%) energy=100
t=913 A1 process critical=biofilter(18%) energy=100
t=937 A0 deposit critical=biofilter(18%) energy=100
t=961 A0 process critical=biofilter(18%) energy=100
t=985 A1 deposit critical=biofilter(18%) energy=100
t=1009 A1 process critical=biofilter(18%) energy=100
t=1033 A0 deposit critical=biofilter(18%) energy=100
t=1081 A1 deposit critical=biofilter(18%) energy=100
t=1345 A0 gather critical=power(17%) energy=81
t=1369 A0 gather critical=power(17%) energy=80
t=1393 A1 gather critical=power(16%) energy=81
t=1417 A0 gather critical=power(16%) energy=79
t=1441 A1 gather critical=power(16%) energy=80
t=1465 A0 gather critical=power(16%) energy=79
t=1489 A1 gather critical=power(16%) energy=79
t=1537 A1 gather critical=power(16%) energy=79
t=2017 A0 noop critical=power(13%) energy=93
t=2041 A0 process critical=power(12%) energy=96
t=2065 A1 noop critical=power(12%) energy=93
t=2089 A1 process critical=power(12%) energy=96
t=2113 A0 deposit critical=power(12%) energy=100
t=2137 A0 process critical=power(12%) energy=100
t=2161 A1 deposit critical=power(12%) energy=100
t=2185 A1 process critical=power(12%) energy=100
t=2209 A0 deposit critical=power(11%) energy=100
t=2233 A0 process critical=power(11%) energy=100
t=2257 A1 deposit critical=power(11%) energy=100
t=2281 A1 process critical=power(11%) energy=100
t=2305 A0 deposit critical=power(11%) energy=100
t=2329 A0 process critical=power(11%) energy=100
t=2353 A1 deposit critical=power(11%) energy=100
t=2377 A1 process critical=power(10%) energy=100
t=2401 A0 deposit critical=power(10%) energy=100
t=2449 A1 deposit critical=power(10%) energy=100
t=2617 A0 gather critical=power(9%) energy=86
t=2641 A0 gather critical=power(9%) energy=86
t=2665 A1 gather critical=power(9%) energy=86
t=2689 A0 gather critical=power(8%) energy=86
t=2713 A1 gather critical=power(8%) energy=86
t=2737 A0 gather critical=power(8%) energy=85
t=2761 A1 gather critical=power(8%) energy=86
t=2809 A1 gather critical=power(8%) energy=85
t=3121 A0 noop critical=power(6%) energy=93
t=3145 A0 process critical=power(6%) energy=96
t=3169 A1 noop critical=power(6%) energy=93
t=3193 A1 process critical=power(5%) energy=96
t=3217 A0 deposit critical=power(5%) energy=100
t=3241 A0 process critical=power(8%) energy=100
t=3265 A1 deposit critical=power(8%) energy=100
t=3289 A1 process critical=power(11%) energy=100
t=3313 A0 deposit critical=power(11%) energy=100
t=3337 A0 process critical=power(13%) energy=100
t=3361 A1 deposit critical=power(13%) energy=100
t=3385 A1 process critical=biofilter(14%) energy=100
t=3409 A0 deposit critical=biofilter(14%) energy=100
t=3433 A0 process critical=biofilter(14%) energy=100
t=3457 A1 deposit critical=biofilter(14%) energy=100
t=3481 A1 process critical=biofilter(14%) energy=100
t=3505 A0 deposit critical=biofilter(14%) energy=100
t=3553 A1 deposit critical=biofilter(14%) energy=100
t=3817 A0 gather critical=biofilter(13%) energy=81
t=3841 A0 gather critical=biofilter(13%) energy=80
t=3865 A1 gather critical=biofilter(13%) energy=81
t=3889 A0 gather critical=biofilter(13%) energy=80
t=3913 A1 gather critical=biofilter(13%) energy=80
t=3937 A0 gather critical=biofilter(13%) energy=79
t=3961 A1 gather critical=biofilter(13%) energy=80
t=4009 A1 gather critical=biofilter(13%) energy=79
t=4465 A0 noop critical=biofilter(12%) energy=90
t=4489 A0 process critical=biofilter(12%) energy=94
t=4513 A1 noop critical=biofilter(12%) energy=90
t=4537 A1 process critical=biofilter(12%) energy=94
t=4561 A0 deposit critical=biofilter(12%) energy=100
t=4585 A0 process critical=biofilter(14%) energy=100
t=4609 A1 deposit critical=biofilter(14%) energy=100
t=4633 A1 process critical=biofilter(16%) energy=100
t=4657 A0 deposit critical=biofilter(16%) energy=100
t=4681 A0 process critical=biofilter(18%) energy=100
t=4705 A1 deposit critical=biofilter(18%) energy=100
t=4729 A1 process critical=biofilter(20%) energy=100
t=4753 A0 deposit critical=power(20%) energy=100
t=4777 A0 process critical=power(20%) energy=100
t=4801 A1 deposit critical=power(19%) energy=100
t=4825 A1 process critical=power(19%) energy=100
t=4849 A0 deposit critical=power(19%) energy=100
t=4897 A1 deposit critical=power(19%) energy=100
t=5065 A0 gather critical=power(18%) energy=86
t=5089 A0 gather critical=power(18%) energy=86
t=5113 A1 gather critical=power(18%) energy=86
t=5137 A0 gather critical=power(17%) energy=86
t=5161 A1 gather critical=power(17%) energy=86
t=5185 A0 gather critical=power(17%) energy=85
t=5209 A1 gather critical=power(17%) energy=86
t=5257 A1 gather critical=power(17%) energy=85
t=5569 A0 noop critical=power(15%) energy=93
t=5593 A0 process critical=power(15%) energy=96
t=5617 A1 noop critical=power(14%) energy=93
t=5641 A1 process critical=power(14%) energy=96
t=5665 A0 deposit critical=power(14%) energy=100
t=5689 A0 process critical=power(17%) energy=100
t=5713 A1 deposit critical=power(17%) energy=100
t=5737 A1 process critical=power(20%) energy=100
t=5761 A0 deposit critical=power(20%) energy=100
t=5785 A0 process critical=power(22%) energy=100
t=5809 A1 deposit critical=power(22%) energy=100
t=5833 A1 process critical=power(25%) energy=100
t=5857 A0 deposit critical=power(25%) energy=100
t=5881 A0 process critical=biofilter(26%) energy=100
t=5905 A1 deposit critical=biofilter(26%) energy=100
t=5929 A1 process critical=biofilter(26%) energy=100
t=5953 A0 deposit critical=biofilter(26%) energy=100
t=6001 A1 deposit critical=biofilter(26%) energy=100
t=6265 A0 gather critical=biofilter(25%) energy=81
t=6289 A0 gather critical=biofilter(25%) energy=80
t=6313 A1 gather critical=biofilter(25%) energy=81
t=6337 A0 gather critical=biofilter(25%) energy=80
t=6361 A1 gather critical=biofilter(25%) energy=80
t=6385 A0 gather critical=biofilter(25%) energy=79
t=6409 A1 gather critical=biofilter(25%) energy=80
t=6457 A1 gather critical=biofilter(25%) energy=79
t=6913 A0 noop critical=biofilter(24%) energy=90
t=6937 A0 process critical=biofilter(24%) energy=94
t=6961 A1 noop critical=biofilter(24%) energy=90
t=6985 A1 process critical=biofilter(24%) energy=94
t=7009 A0 deposit critical=biofilter(24%) energy=100
t=7033 A0 process critical=biofilter(26%) energy=100
t=7057 A1 deposit critical=biofilter(26%) energy=100
t=7081 A1 process critical=biofilter(28%) energy=100
t=7105 A0 deposit critical=biofilter(28%) energy=100
t=7129 A0 process critical=power(29%) energy=100
t=7153 A1 deposit critical=power(29%) energy=100
t=7177 A1 process critical=power(29%) energy=100
t=7201 A0 deposit critical=power(29%) energy=100
t=7225 A0 process critical=power(29%) energy=100
t=7249 A1 deposit critical=power(28%) energy=100
t=7273 A1 process critical=power(28%) energy=100
t=7297 A0 deposit critical=power(28%) energy=100
t=7345 A1 deposit critical=power(28%) energy=100
t=7513 A0 gather critical=power(27%) energy=86
t=7537 A0 gather critical=power(27%) energy=86
t=7561 A1 gather critical=power(27%) energy=86
t=7585 A0 gather critical=power(26%) energy=86
t=7609 A1 gather critical=power(26%) energy=86
t=7633 A0 gather critical=power(26%) energy=85
t=7657 A1 gather critical=power(26%) energy=86
t=7705 A1 gather critical=power(26%) energy=85
t=8017 A0 noop critical=power(24%) energy=93
t=8041 A0 process critical=power(24%) energy=96
t=8065 A1 noop critical=power(23%) energy=93
t=8089 A1 process critical=power(23%) energy=96
t=8113 A0 deposit critical=power(23%) energy=100
t=8137 A0 process critical=power(26%) energy=100
t=8161 A1 deposit critical=power(26%) energy=100
t=8185 A1 process critical=thermal(27%) energy=100
t=8209 A0 deposit critical=thermal(27%) energy=100
t=8233 A0 process critical=thermal(27%) energy=100
t=8257 A1 deposit critical=thermal(27%) energy=100
t=8281 A1 process critical=thermal(27%) energy=100
t=8305 A0 deposit critical=thermal(27%) energy=100
t=8329 A0 process critical=thermal(27%) energy=100
t=8353 A1 deposit critical=thermal(27%) energy=100
t=8377 A1 process critical=thermal(27%) energy=100
t=8401 A0 deposit critical=thermal(26%) energy=100
t=8449 A1 deposit critical=thermal(26%) energy=100
t=8593 A0 gather critical=thermal(26%) energy=88
t=8617 A0 gather critical=thermal(26%) energy=88
t=8641 A1 gather critical=thermal(26%) energy=88
t=8665 A0 gather critical=thermal(26%) energy=87
t=8689 A1 gather critical=thermal(25%) energy=88
t=8713 A0 gather critical=thermal(25%) energy=86
t=8737 A1 gather critical=thermal(25%) energy=87
t=8785 A1 gather critical=thermal(25%) energy=86
t=9049 A0 noop critical=thermal(24%) energy=92
t=9073 A0 process critical=thermal(24%) energy=96
t=9097 A1 noop critical=thermal(24%) energy=92
t=9121 A1 process critical=thermal(24%) energy=96
t=9145 A0 deposit critical=thermal(24%) energy=100
t=9169 A0 process critical=thermal(26%) energy=100
t=9193 A1 deposit critical=thermal(26%) energy=100
t=9217 A1 process critical=thermal(26%) energy=100
t=9241 A0 deposit critical=thermal(26%) energy=100
t=9265 A0 process critical=thermal(28%) energy=100
t=9289 A1 deposit critical=thermal(28%) energy=100
t=9313 A1 process critical=thermal(29%) energy=100
t=9337 A0 deposit critical=thermal(29%) energy=100
t=9361 A0 process critical=thermal(30%) energy=100
t=9385 A1 deposit critical=thermal(30%) energy=100
t=9409 A1 process critical=power(30%) energy=100
t=9433 A0 deposit critical=power(30%) energy=100
t=9481 A1 deposit critical=power(30%) energy=100
t=9649 A0 gather critical=power(29%) energy=86
t=9673 A0 gather critical=power(29%) energy=86
t=9697 A1 gather critical=power(28%) energy=86
t=9721 A0 gather critical=power(28%) energy=86
t=9745 A1 gather critical=power(28%) energy=86
t=9769 A0 gather critical=power(28%) energy=85
t=9793 A1 gather critical=power(28%) energy=86
t=9841 A1 gather critical=power(27%) energy=85
t=10153 A0 noop critical=power(26%) energy=93
t=10177 A0 process critical=power(25%) energy=96
t=10201 A1 noop critical=power(25%) energy=93
t=10225 A1 process critical=power(25%) energy=96
t=10249 A0 deposit critical=power(25%) energy=100
t=10273 A0 process critical=power(28%) energy=100
t=10297 A1 deposit critical=power(28%) energy=100
t=10321 A1 process critical=power(29%) energy=100
t=10345 A0 deposit critical=power(28%) energy=100
t=10369 A0 process critical=thermal(29%) energy=100
t=10393 A1 deposit critical=thermal(29%) energy=100
t=10417 A1 process critical=thermal(29%) energy=100
t=10441 A0 deposit critical=thermal(29%) energy=100
t=10465 A0 process critical=thermal(29%) energy=100
t=10489 A1 deposit critical=thermal(29%) energy=100
t=10513 A1 process critical=thermal(29%) energy=100
t=10537 A0 deposit critical=thermal(28%) energy=100
t=10585 A1 deposit critical=thermal(28%) energy=100
t=10729 A0 gather critical=thermal(28%) energy=88
t=10753 A0 gather critical=thermal(28%) energy=88
t=10777 A1 gather critical=thermal(28%) energy=88
t=10801 A0 gather critical=thermal(27%) energy=87
t=10825 A1 gather critical=thermal(27%) energy=88
t=10849 A0 gather critical=thermal(27%) energy=86
t=10873 A1 gather critical=thermal(27%) energy=87
t=10921 A1 gather critical=thermal(27%) energy=86
t=11185 A0 noop critical=thermal(26%) energy=92
t=11209 A0 process critical=thermal(26%) energy=96
t=11233 A1 noop critical=thermal(26%) energy=92
t=11257 A1 process critical=thermal(26%) energy=96
t=11281 A0 deposit critical=thermal(26%) energy=100
t=11305 A0 process critical=thermal(27%) energy=100
t=11329 A1 deposit critical=thermal(27%) energy=100
t=11353 A1 process critical=thermal(27%) energy=100
t=11377 A0 deposit critical=thermal(27%) energy=100
t=11401 A0 process critical=thermal(28%) energy=100
t=11425 A1 deposit critical=thermal(28%) energy=100
t=11449 A1 process critical=power(29%) energy=100
t=11473 A0 deposit critical=power(28%) energy=100
t=11497 A0 process critical=power(28%) energy=100
t=11521 A1 deposit critical=power(28%) energy=100
t=11545 A1 process critical=power(28%) energy=100
t=11569 A0 deposit critical=power(28%) energy=100
t=11617 A1 deposit critical=power(28%) energy=100
t=11785 A0 gather critical=power(27%) energy=86
t=11809 A0 gather critical=power(26%) energy=86
t=11833 A1 gather critical=power(26%) energy=86
t=11857 A0 gather critical=power(26%) energy=86
t=11881 A1 gather critical=power(26%) energy=86
t=11905 A0 gather critical=power(26%) energy=85
t=11929 A1 gather critical=power(26%) energy=86
t=11977 A1 gather critical=power(25%) energy=85
t=12289 A0 noop critical=power(23%) energy=93
t=12313 A0 process critical=power(23%) energy=96
t=12337 A1 noop critical=power(23%) energy=93
t=12361 A1 process critical=power(23%) energy=96
t=12385 A0 deposit critical=power(23%) energy=100
t=12409 A0 process critical=power(26%) energy=100
t=12433 A1 deposit critical=power(26%) energy=100
t=12457 A1 process critical=power(26%) energy=100
t=12481 A0 deposit critical=power(26%) energy=100
t=12505 A0 process critical=power(28%) energy=100
t=12529 A1 deposit critical=power(28%) energy=100
t=12553 A1 process critical=power(29%) energy=100
t=12577 A0 deposit critical=power(29%) energy=100
t=12601 A0 process critical=thermal(29%) energy=100
t=12625 A1 deposit critical=thermal(29%) energy=100
t=12649 A1 process critical=thermal(29%) energy=100
t=12673 A0 deposit critical=thermal(28%) energy=100
t=12721 A1 deposit critical=thermal(28%) energy=100
t=12865 A0 gather critical=thermal(28%) energy=88
t=12889 A0 gather critical=thermal(28%) energy=88
t=12913 A1 gather critical=thermal(28%) energy=88
t=12937 A0 gather critical=thermal(27%) energy=87
t=12961 A1 gather critical=thermal(27%) energy=88
t=12985 A0 gather critical=thermal(27%) energy=86
t=13009 A1 gather critical=thermal(27%) energy=87
t=13057 A1 gather critical=thermal(27%) energy=86
t=13321 A0 noop critical=thermal(26%) energy=92
t=13345 A0 process critical=thermal(26%) energy=96
t=13369 A1 noop critical=thermal(26%) energy=92
t=13393 A1 process critical=thermal(26%) energy=96
t=13417 A0 deposit critical=thermal(26%) energy=100
t=13441 A0 process critical=thermal(27%) energy=100
t=13465 A1 deposit critical=thermal(27%) energy=100
t=13489 A1 process critical=power(27%) energy=100
t=13513 A0 deposit critical=power(27%) energy=100
t=13537 A0 process critical=power(27%) energy=100
t=13561 A1 deposit critical=power(27%) energy=100
t=13585 A1 process critical=power(26%) energy=100
t=13609 A0 deposit critical=power(26%) energy=100
t=13633 A0 process critical=power(26%) energy=100
t=13657 A1 deposit critical=power(26%) energy=100
t=13681 A1 process critical=power(26%) energy=100
t=13705 A0 deposit critical=power(26%) energy=100
t=13753 A1 deposit critical=power(25%) energy=100
t=13921 A0 gather critical=power(24%) energy=86
t=13945 A0 gather critical=power(24%) energy=86
t=13969 A1 gather critical=power(24%) energy=86
t=13993 A0 gather critical=power(24%) energy=86
t=14017 A1 gather critical=power(24%) energy=86
t=14041 A0 gather critical=power(24%) energy=85
t=14065 A1 gather critical=power(24%) energy=86
t=14113 A1 gather critical=power(23%) energy=85
t=14425 A0 noop critical=power(21%) energy=93
t=14449 A0 process critical=power(21%) energy=96
t=14473 A1 noop critical=power(21%) energy=93
t=14497 A1 process critical=power(21%) energy=96
t=14521 A0 deposit critical=power(21%) energy=100
t=14545 A0 process critical=power(24%) energy=100
t=14569 A1 deposit critical=power(23%) energy=100
t=14593 A1 process critical=power(24%) energy=100
t=14617 A0 deposit critical=power(24%) energy=100
t=14641 A0 process critical=power(26%) energy=100
t=14665 A1 deposit critical=power(26%) energy=100
t=14689 A1 process critical=biofilter(27%) energy=100
t=14713 A0 deposit critical=power(27%) energy=100
t=14737 A0 process critical=biofilter(27%) energy=100
t=14761 A1 deposit critical=biofilter(27%) energy=100
t=14785 A1 process critical=biofilter(27%) energy=100
t=14809 A0 deposit critical=biofilter(26%) energy=100
t=14857 A1 deposit critical=biofilter(26%) energy=100
t=15121 A0 gather critical=biofilter(26%) energy=81
t=15145 A0 gather critical=biofilter(26%) energy=80
t=15169 A1 gather critical=biofilter(26%) energy=81
t=15193 A0 gather critical=biofilter(26%) energy=80
t=15217 A1 gather critical=biofilter(26%) energy=80
t=15241 A0 gather critical=biofilter(26%) energy=79
t=15265 A1 gather critical=biofilter(26%) energy=80
t=15313 A1 gather critical=biofilter(26%) energy=79
t=15769 A0 noop critical=power(24%) energy=90
t=15793 A0 process critical=power(24%) energy=94
t=15817 A1 noop critical=power(24%) energy=90
t=15841 A1 process critical=power(24%) energy=94
t=15865 A0 deposit critical=power(23%) energy=100
t=15889 A0 process critical=power(23%) energy=100
t=15913 A1 deposit critical=power(23%) energy=100
t=15937 A1 process critical=power(23%) energy=100
t=15961 A0 deposit critical=power(23%) energy=100
t=15985 A0 process critical=power(23%) energy=100
t=16009 A1 deposit critical=power(23%) energy=100
t=16033 A1 process critical=power(22%) energy=100
t=16057 A0 deposit critical=power(22%) energy=100
t=16081 A0 process critical=power(22%) energy=100
t=16105 A1 deposit critical=power(22%) energy=100
t=16129 A1 process critical=power(22%) energy=100
t=16153 A0 deposit critical=power(22%) energy=100
t=16201 A1 deposit critical=power(21%) energy=100
t=16369 A0 gather critical=power(20%) energy=86
t=16393 A0 gather critical=power(20%) energy=86
t=16417 A1 gather critical=power(20%) energy=86
t=16441 A0 gather critical=power(20%) energy=86
t=16465 A1 gather critical=power(20%) energy=86
t=16489 A0 gather critical=power(20%) energy=85
t=16513 A1 gather critical=power(19%) energy=86
t=16561 A1 gather critical=power(19%) energy=85
t=16873 A0 noop critical=power(17%) energy=93
t=16897 A0 process critical=power(17%) energy=96
t=16921 A1 noop critical=power(17%) energy=93
t=16945 A1 process critical=power(17%) energy=96
t=16969 A0 deposit critical=power(17%) energy=100
t=16993 A0 process critical=power(20%) energy=100
t=17017 A1 deposit critical=power(19%) energy=100
t=17041 A1 process critical=thermal(20%) energy=100
t=17065 A0 deposit critical=thermal(20%) energy=100
t=17089 A0 process critical=thermal(20%) energy=100
t=17113 A1 deposit critical=thermal(20%) energy=100
t=17137 A1 process critical=thermal(20%) energy=100
t=17161 A0 deposit critical=thermal(20%) energy=100
t=17185 A0 process critical=thermal(20%) energy=100
t=17209 A1 deposit critical=thermal(19%) energy=100
t=17233 A1 process critical=thermal(19%) energy=100
t=17257 A0 deposit critical=thermal(19%) energy=100
t=17305 A1 deposit critical=thermal(19%) energy=100
t=17449 A0 gather critical=thermal(19%) energy=88
t=17473 A0 gather critical=thermal(18%) energy=88
t=17497 A1 gather critical=thermal(18%) energy=88
t=17521 A0 gather critical=thermal(18%) energy=87
t=17545 A1 gather critical=thermal(18%) energy=88
t=17569 A0 gather critical=thermal(18%) energy=86
t=17593 A1 gather critical=thermal(18%) energy=87
t=17641 A1 gather critical=thermal(18%) energy=86
t=17905 A0 noop critical=thermal(17%) energy=92
t=17929 A0 process critical=thermal(17%) energy=96
t=17953 A1 noop critical=thermal(17%) energy=92
t=17977 A1 process critical=thermal(17%) energy=96
