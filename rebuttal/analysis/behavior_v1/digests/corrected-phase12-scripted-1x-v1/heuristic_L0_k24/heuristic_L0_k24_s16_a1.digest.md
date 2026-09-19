## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k24/s16_a1 controller=heuristic condition=heuristic_L0_k24 config=level0_1x arm=k24 K=24 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=35.41 cv=1.02 dispatches=509 log_steps=440 deposits(bin)=133
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=7551 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=29 P=19 B=17 (OBS t=2021) I=100.0
t=3600 20% T=33 P=15 B=30 (OBS t=3502) I=100.0
t=5400 30% T=25 P=27 B=36 (OBS t=5513) I=100.0
t=7200 40% T=27 P=24 B=40 (OBS t=7022) I=100.0
t=9000 50% T=32 P=30 B=36 (OBS t=9010) I=100.0
t=10800 60% T=32 P=29 B=33 (OBS t=11022) I=100.0
t=12600 70% T=30 P=30 B=30 (OBS t=12509) I=100.0
t=14400 80% T=48 P=26 B=27 (OBS t=14538) I=100.0
t=16200 90% T=58 P=22 B=24 (OBS t=16000) I=100.0
t=18000 100% T=62 P=22 B=21 (OBS t=18006) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=731 biofilter first <= 25% (controller critical= readout)
t=1352 power first <= 25% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1100 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 374t in 5 spans
t=1100-2245 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 213t in 5 spans
t=2245-3464 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 272t in 5 spans
t=3464-4380 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 244t in 4 spans
t=4380-5669 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 332t in 5 spans
t=5669-6518 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 186t in 3 spans
t=6518-7428 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 141t in 2 spans
t=7428-8258 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 161t in 4 spans
t=8258-9259 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 365t in 5 spans
t=9259-10262 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 252t in 3 spans
t=10262-11291 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 321t in 4 spans
t=11291-12204 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 226t in 4 spans
t=12204-13462 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 284t in 5 spans
t=13462-14626 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 187t in 4 spans
t=14626-15243 A0.C15 Z0>Z3 150t | gather x1 Z3(P) | >Z0 149t | process x1 | deposit x1 | idle 124t in 2 spans
t=15243-16541 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 279t in 5 spans
t=16541-17584 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 314t in 5 spans
t=17584-18000 A0.C18 Z0>Z1 229t | gather x3 Z1(B/T)x3
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={1: 1, 3: 1, 4: 16} zone_lanes={'T': 20, 'B/T': 27, 'P': 21} mean_cycle=999t idle=4275t (23.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 68, 'noop': 17, 'process': 65, 'deposit': 65}
t=36-1155 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 403t in 5 spans
t=1155-2140 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 196t in 5 spans
t=2140-3291 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 166t in 2 spans
t=3291-4303 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 315t in 4 spans
t=4303-5656 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 357t in 5 spans
t=5656-6145 A1.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 75t in 2 spans
t=6145-7197 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 249t in 5 spans
t=7197-8128 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 288t in 5 spans
t=8128-9126 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 319t in 5 spans
t=9126-10171 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 355t in 5 spans
t=10171-11145 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 289t in 4 spans
t=11145-12016 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 215t in 4 spans
t=12016-12885 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 185t in 3 spans
t=12885-13881 A1.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 213t in 4 spans
t=13881-14731 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 204t in 4 spans
t=14731-15951 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 250t in 5 spans
t=15951-16952 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 127t in 3 spans
t=16952-18000 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x3 | deposit x3 | idle 198t in 3 spans
t=0-18000 A1 SUMMARY cycles=18 gathers/trip={1: 1, 4: 17} zone_lanes={'T': 21, 'P': 36, 'B/T': 12} mean_cycle=998t idle=4404t (24.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 69, 'noop': 18, 'process': 68, 'deposit': 68}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17627-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17627 A1 noop critical=power(22%) energy=92
t=17661 A1 process critical=power(21%) energy=97
t=17724 A1 deposit critical=power(21%) energy=100
t=17756 A1 process critical=biofilter(21%) energy=100
t=17835 A1 deposit critical=biofilter(21%) energy=100
t=17867 A0 gather critical=biofilter(21%) energy=100
t=17885 A1 process critical=biofilter(21%) energy=100
t=17908 A0 gather critical=biofilter(21%) energy=99
t=17956 A1 deposit critical=biofilter(21%) energy=100
t=17991 A0 gather critical=biofilter(21%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=48 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 12} bin_action_starts=35 | per-agent A0:22 A1:26
t=3600-5400 log_steps=40 {'gather': 12, 'noop': 4, 'process': 12, 'deposit': 12} bin_action_starts=29 | per-agent A0:22 A1:18
t=5400-7200 log_steps=44 {'process': 14, 'deposit': 13, 'gather': 13, 'noop': 4} bin_action_starts=36 | per-agent A0:23 A1:21
t=7200-9000 log_steps=53 {'deposit': 17, 'process': 16, 'gather': 16, 'noop': 4} bin_action_starts=39 | per-agent A0:29 A1:24
t=9000-10800 log_steps=44 {'process': 13, 'deposit': 12, 'gather': 16, 'noop': 3} bin_action_starts=37 | per-agent A0:21 A1:23
t=10800-12600 log_steps=50 {'noop': 4, 'deposit': 16, 'process': 15, 'gather': 15} bin_action_starts=37 | per-agent A0:25 A1:25
t=12600-14400 log_steps=44 {'gather': 13, 'process': 14, 'deposit': 13, 'noop': 4} bin_action_starts=34 | per-agent A0:19 A1:25
t=14400-16200 log_steps=35 {'process': 11, 'deposit': 11, 'gather': 10, 'noop': 3} bin_action_starts=28 | per-agent A0:14 A1:21
t=16200-18000 log_steps=46 {'gather': 14, 'deposit': 15, 'process': 14, 'noop': 3} bin_action_starts=34 | per-agent A0:23 A1:23
t=0-18000 critical-lane priority flips per 1000 ticks: 0:1 1000:2 3000:1 4000:1 5000:1 6000:1 7000:3 8000:1 10000:2 12000:4 13000:2 14000:4 17000:1
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 25/137

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=16 A1 move_to critical=thermal(20%) energy=100
t=200 A0 gather critical=thermal(19%) energy=100
t=234 A1 gather critical=thermal(19%) energy=100
t=259 A0 gather critical=thermal(19%) energy=99
t=280 A1 gather critical=thermal(19%) energy=99
t=310 A0 gather critical=thermal(19%) energy=98
t=334 A1 gather critical=thermal(19%) energy=98
t=348 A0 gather critical=thermal(19%) energy=97
t=379 A1 gather critical=thermal(19%) energy=97
t=586 A0 noop critical=thermal(18%) energy=92
t=612 A1 noop critical=thermal(18%) energy=92
t=646 A0 process critical=thermal(18%) energy=100
t=669 A1 process critical=thermal(17%) energy=100
t=714 A0 deposit critical=thermal(17%) energy=100
t=731 A1 deposit critical=biofilter(19%) energy=100
t=765 A0 process critical=biofilter(19%) energy=100
t=771 A1 process critical=biofilter(19%) energy=100
t=822 A0 deposit critical=biofilter(19%) energy=100
t=868 A1 deposit critical=biofilter(19%) energy=100
t=888 A0 process critical=biofilter(18%) energy=100
t=916 A1 process critical=biofilter(18%) energy=100
t=926 A0 deposit critical=biofilter(18%) energy=100
t=951 A0 process critical=biofilter(18%) energy=100
t=982 A1 deposit critical=biofilter(18%) energy=100
t=1002 A0 deposit critical=biofilter(18%) energy=100
t=1039 A1 process critical=biofilter(18%) energy=100
t=1111 A1 deposit critical=biofilter(18%) energy=100
t=1352 A0 gather critical=power(17%) energy=100
t=1377 A1 gather critical=power(17%) energy=100
t=1402 A0 gather critical=power(16%) energy=99
t=1438 A1 gather critical=power(16%) energy=100
t=1452 A0 gather critical=power(16%) energy=99
t=1487 A1 gather critical=power(16%) energy=99
t=1504 A0 gather critical=power(16%) energy=98
t=1518 A1 gather critical=power(16%) energy=99
t=1804 A1 noop critical=power(14%) energy=91
t=1829 A1 process critical=power(14%) energy=95
t=1879 A1 deposit critical=power(13%) energy=100
t=1892 A0 noop critical=power(16%) energy=91
t=1893 A1 process critical=power(16%) energy=100
t=1918 A0 process critical=power(16%) energy=95
t=1935 A1 deposit critical=power(16%) energy=100
t=1953 A1 process critical=biofilter(17%) energy=100
t=1970 A0 deposit critical=biofilter(17%) energy=100
t=1995 A0 process critical=biofilter(17%) energy=100
t=2021 A1 deposit critical=biofilter(17%) energy=100
t=2022 A1 process critical=biofilter(17%) energy=100
t=2042 A0 deposit critical=biofilter(16%) energy=100
t=2071 A0 process critical=biofilter(16%) energy=100
t=2099 A1 deposit critical=biofilter(16%) energy=100
t=2146 A0 deposit critical=biofilter(16%) energy=100
t=2151 A0 process critical=biofilter(16%) energy=100
t=2200 A0 deposit critical=biofilter(16%) energy=100
t=2399 A1 gather critical=biofilter(16%) energy=100
t=2428 A1 gather critical=biofilter(16%) energy=99
t=2456 A1 gather critical=biofilter(16%) energy=99
t=2492 A1 gather critical=biofilter(16%) energy=98
t=2518 A0 gather critical=biofilter(16%) energy=100
t=2600 A0 gather critical=biofilter(16%) energy=99
t=2640 A0 gather critical=biofilter(15%) energy=99
t=2672 A0 gather critical=biofilter(15%) energy=98
t=2926 A1 noop critical=biofilter(15%) energy=92
t=2950 A1 process critical=biofilter(15%) energy=95
t=2983 A1 deposit critical=biofilter(15%) energy=100
t=2991 A1 process critical=biofilter(17%) energy=100
t=3028 A1 deposit critical=biofilter(17%) energy=100
t=3052 A0 noop critical=power(18%) energy=92
t=3091 A1 process critical=power(18%) energy=100
t=3123 A0 process critical=power(18%) energy=100
t=3138 A1 deposit critical=power(18%) energy=100
t=3145 A1 process critical=power(18%) energy=100
t=3164 A0 deposit critical=power(18%) energy=100
t=3200 A0 process critical=power(17%) energy=100
t=3231 A1 deposit critical=power(17%) energy=100
t=3237 A0 deposit critical=power(17%) energy=100
t=3299 A0 process critical=power(17%) energy=100
t=3332 A0 deposit critical=power(17%) energy=100
t=3373 A0 process critical=power(16%) energy=100
t=3418 A0 deposit critical=power(16%) energy=100
t=3481 A1 gather critical=power(16%) energy=100
t=3502 A1 gather critical=power(15%) energy=100
t=3535 A1 gather critical=power(15%) energy=99
t=3571 A1 gather critical=power(15%) energy=99
t=3639 A0 gather critical=power(15%) energy=100
t=3662 A0 gather critical=power(14%) energy=100
t=3681 A0 gather critical=power(14%) energy=99
t=3700 A0 gather critical=power(14%) energy=99
t=3825 A1 noop critical=power(13%) energy=91
t=3862 A1 process critical=power(13%) energy=97
t=3914 A1 deposit critical=power(13%) energy=100
t=3915 A1 process critical=power(16%) energy=100
t=3973 A0 noop critical=power(16%) energy=91
t=3983 A1 deposit critical=power(16%) energy=100
t=4010 A0 process critical=power(18%) energy=96
t=4050 A1 process critical=power(18%) energy=100
t=4063 A0 deposit critical=power(18%) energy=100
t=4102 A0 process critical=power(21%) energy=100
t=4126 A1 deposit critical=power(21%) energy=100
t=4127 A1 process critical=power(24%) energy=100
t=4153 A0 deposit critical=power(23%) energy=100
t=4179 A0 process critical=power(26%) energy=100
t=4221 A1 deposit critical=power(26%) energy=100
t=4237 A0 deposit critical=biofilter(29%) energy=100
t=4307 A0 process critical=biofilter(29%) energy=100
t=4338 A0 deposit critical=biofilter(29%) energy=100
t=4588 A1 gather critical=biofilter(28%) energy=100
t=4614 A1 gather critical=biofilter(28%) energy=99
t=4643 A0 gather critical=biofilter(28%) energy=100
t=4670 A1 gather critical=biofilter(28%) energy=99
t=4695 A0 gather critical=biofilter(28%) energy=99
t=4730 A1 gather critical=biofilter(28%) energy=98
t=4769 A0 gather critical=biofilter(28%) energy=99
t=4801 A0 gather critical=biofilter(28%) energy=98
t=5159 A1 noop critical=thermal(27%) energy=92
t=5197 A0 noop critical=thermal(27%) energy=91
t=5203 A1 process critical=thermal(26%) energy=99
t=5238 A0 process critical=thermal(26%) energy=97
t=5252 A1 deposit critical=thermal(26%) energy=100
t=5269 A1 process critical=thermal(26%) energy=100
t=5291 A0 deposit critical=thermal(26%) energy=100
t=5300 A0 process critical=thermal(26%) energy=100
t=5361 A1 deposit critical=thermal(26%) energy=100
t=5395 A0 deposit critical=thermal(26%) energy=100
t=5409 A1 process critical=thermal(26%) energy=100
t=5447 A0 process critical=thermal(26%) energy=100
t=5448 A1 deposit critical=thermal(26%) energy=100
t=5487 A1 process critical=thermal(25%) energy=100
t=5513 A0 deposit critical=thermal(25%) energy=100
t=5541 A0 process critical=thermal(25%) energy=100
t=5577 A1 deposit critical=thermal(25%) energy=100
t=5604 A0 deposit critical=thermal(25%) energy=100
t=5802 A1 gather critical=thermal(24%) energy=100
t=5812 A0 gather critical=thermal(24%) energy=100
t=5864 A0 gather critical=thermal(24%) energy=99
t=5886 A0 gather critical=thermal(24%) energy=98
t=5912 A0 gather critical=thermal(24%) energy=97
t=6020 A1 noop critical=thermal(23%) energy=92
t=6059 A1 process critical=thermal(23%) energy=98
t=6093 A1 deposit critical=thermal(23%) energy=100
t=6159 A0 noop critical=power(23%) energy=95
t=6180 A0 process critical=power(23%) energy=98
t=6220 A0 deposit critical=power(23%) energy=100
t=6240 A0 process critical=power(23%) energy=100
t=6281 A0 deposit critical=power(22%) energy=100
t=6282 A0 process critical=power(22%) energy=100
t=6316 A1 gather critical=power(22%) energy=100
t=6330 A0 deposit critical=power(22%) energy=100
t=6383 A0 process critical=power(22%) energy=100
t=6389 A1 gather critical=power(22%) energy=100
t=6420 A0 deposit critical=power(22%) energy=100
t=6464 A1 gather critical=power(21%) energy=99
t=6529 A1 gather critical=power(21%) energy=99
t=6697 A0 gather critical=power(20%) energy=100
t=6722 A0 gather critical=power(20%) energy=100
t=6755 A0 gather critical=power(19%) energy=99
t=6771 A0 gather critical=power(19%) energy=99
t=6808 A1 noop critical=power(19%) energy=95
t=6856 A1 process critical=power(19%) energy=100
t=6910 A1 deposit critical=power(19%) energy=100
t=6931 A1 process critical=power(21%) energy=100
t=6963 A1 deposit critical=power(21%) energy=100
t=6987 A1 process critical=power(24%) energy=100
t=7022 A1 deposit critical=power(24%) energy=100
t=7052 A1 process critical=thermal(27%) energy=100
t=7107 A0 noop critical=power(26%) energy=98
t=7123 A1 deposit critical=power(26%) energy=100
t=7158 A0 process critical=thermal(26%) energy=100
t=7203 A0 deposit critical=thermal(26%) energy=100
t=7207 A0 process critical=thermal(26%) energy=100
t=7247 A0 deposit critical=thermal(26%) energy=100
t=7248 A0 process critical=thermal(26%) energy=100
t=7282 A0 deposit critical=thermal(26%) energy=100
t=7288 A0 process critical=thermal(26%) energy=100
t=7340 A1 gather critical=thermal(25%) energy=100
t=7355 A0 deposit critical=thermal(25%) energy=100
t=7384 A1 gather critical=thermal(25%) energy=99
t=7425 A1 gather critical=thermal(25%) energy=98
t=7455 A1 gather critical=thermal(25%) energy=97
t=7578 A0 gather critical=thermal(25%) energy=100
t=7602 A0 gather critical=thermal(24%) energy=99
t=7642 A0 gather critical=thermal(24%) energy=98
t=7677 A0 gather critical=thermal(24%) energy=97
t=7700 A1 noop critical=thermal(24%) energy=91
t=7743 A1 process critical=thermal(24%) energy=98
t=7795 A1 deposit critical=thermal(24%) energy=100
t=7819 A1 process critical=thermal(25%) energy=100
t=7880 A1 deposit critical=thermal(24%) energy=100
t=7913 A1 process critical=thermal(25%) energy=100
t=7945 A0 noop critical=thermal(25%) energy=93
t=7946 A1 deposit critical=thermal(25%) energy=100
t=7973 A0 process critical=thermal(26%) energy=97
t=7989 A1 process critical=thermal(26%) energy=100
t=8007 A0 deposit critical=thermal(26%) energy=100
t=8032 A0 process critical=thermal(27%) energy=100
t=8064 A1 deposit critical=thermal(27%) energy=100
t=8065 A0 deposit critical=thermal(28%) energy=100
t=8139 A0 process critical=thermal(28%) energy=100
t=8173 A0 deposit critical=thermal(28%) energy=100
t=8181 A0 process critical=thermal(29%) energy=100
t=8223 A0 deposit critical=thermal(29%) energy=100
t=8278 A1 gather critical=thermal(30%) energy=100
t=8299 A1 gather critical=thermal(30%) energy=99
t=8351 A1 gather critical=thermal(30%) energy=98
t=8396 A1 gather critical=thermal(30%) energy=97
t=8407 A0 gather critical=thermal(29%) energy=100
t=8462 A0 gather critical=thermal(29%) energy=99
t=8489 A0 gather critical=thermal(29%) energy=98
t=8518 A0 gather critical=thermal(29%) energy=97
t=8667 A1 noop critical=thermal(29%) energy=98
t=8697 A1 process critical=thermal(28%) energy=100
t=8742 A1 deposit critical=thermal(28%) energy=100
t=8754 A0 noop critical=thermal(29%) energy=91
t=8770 A1 process critical=thermal(29%) energy=100
t=8789 A0 process critical=thermal(29%) energy=96
t=8827 A1 deposit critical=thermal(29%) energy=100
t=8851 A0 deposit critical=thermal(30%) energy=100
t=8874 A1 process critical=power(30%) energy=100
t=8909 A0 process critical=power(30%) energy=100
t=8947 A1 deposit critical=power(30%) energy=100
t=8970 A0 deposit critical=power(30%) energy=100
t=9010 A1 process critical=power(30%) energy=100
t=9051 A0 process critical=power(29%) energy=100
t=9070 A1 deposit critical=power(29%) energy=100
t=9117 A0 deposit critical=power(29%) energy=100
t=9127 A0 process critical=power(29%) energy=100
t=9187 A0 deposit critical=power(29%) energy=100
t=9305 A1 gather critical=power(28%) energy=100
t=9342 A1 gather critical=power(28%) energy=100
t=9382 A1 gather critical=power(27%) energy=99
t=9400 A1 gather critical=power(27%) energy=99
t=9457 A0 gather critical=power(27%) energy=100
t=9505 A0 gather critical=power(27%) energy=100
t=9530 A0 gather critical=power(26%) energy=99
t=9564 A0 gather critical=power(26%) energy=99
t=9676 A1 noop critical=power(25%) energy=94
t=9728 A1 process critical=power(25%) energy=100
t=9787 A1 deposit critical=power(25%) energy=100
t=9828 A1 process critical=power(28%) energy=100
t=9842 A0 noop critical=power(27%) energy=93
t=9862 A0 process critical=power(27%) energy=96
t=9896 A1 deposit critical=power(27%) energy=100
t=9920 A0 deposit critical=power(30%) energy=100
t=9947 A1 process critical=power(31%) energy=100
t=9964 A0 process critical=power(31%) energy=100
t=9987 A1 deposit critical=power(31%) energy=100
t=10010 A1 process critical=power(31%) energy=100
t=10056 A0 deposit critical=power(31%) energy=100
t=10084 A1 deposit critical=thermal(31%) energy=100
t=10111 A0 process critical=thermal(31%) energy=100
t=10180 A0 deposit critical=thermal(31%) energy=100
t=10204 A0 process critical=thermal(31%) energy=100
t=10237 A0 deposit critical=thermal(31%) energy=100
t=10314 A1 gather critical=thermal(30%) energy=100
t=10337 A1 gather critical=thermal(30%) energy=99
t=10363 A1 gather critical=thermal(30%) energy=98
t=10414 A0 gather critical=thermal(30%) energy=100
t=10431 A1 gather critical=thermal(30%) energy=97
t=10466 A0 gather critical=thermal(30%) energy=99
t=10534 A0 gather critical=thermal(29%) energy=98
t=10567 A0 gather critical=thermal(29%) energy=97
t=10711 A1 noop critical=thermal(29%) energy=96
t=10716 A1 process critical=thermal(29%) energy=97
t=10750 A1 deposit critical=thermal(29%) energy=100
t=10776 A1 process critical=thermal(30%) energy=100
t=10807 A0 noop critical=thermal(29%) energy=92
t=10835 A1 deposit critical=thermal(29%) energy=100
t=10878 A0 process critical=power(30%) energy=100
t=10890 A1 process critical=power(30%) energy=100
t=10934 A0 deposit critical=power(30%) energy=100
t=10970 A1 deposit critical=power(30%) energy=100
t=10993 A0 process critical=power(29%) energy=100
t=11022 A1 process critical=power(29%) energy=100
t=11067 A0 deposit critical=power(29%) energy=100
t=11085 A1 deposit critical=power(29%) energy=100
t=11112 A0 process critical=power(29%) energy=100
t=11160 A0 deposit critical=power(28%) energy=100
t=11165 A0 process critical=power(28%) energy=100
t=11246 A0 deposit critical=power(28%) energy=100
t=11319 A1 gather critical=power(27%) energy=100
t=11346 A1 gather critical=power(27%) energy=100
t=11367 A1 gather critical=power(27%) energy=99
t=11385 A1 gather critical=power(27%) energy=99
t=11481 A0 gather critical=power(26%) energy=100
t=11498 A0 gather critical=power(26%) energy=100
t=11519 A0 gather critical=power(26%) energy=99
t=11538 A0 gather critical=power(26%) energy=99
t=11642 A1 noop critical=power(25%) energy=91
t=11676 A1 process critical=power(25%) energy=96
t=11711 A1 deposit critical=power(25%) energy=100
t=11745 A1 process critical=power(28%) energy=100
t=11777 A1 deposit critical=power(28%) energy=100
t=11794 A1 process critical=power(28%) energy=100
t=11818 A0 noop critical=power(28%) energy=91
t=11843 A0 process critical=power(28%) energy=94
t=11894 A1 deposit critical=power(28%) energy=100
t=11923 A0 deposit critical=power(29%) energy=100
t=11935 A1 process critical=power(30%) energy=100
t=11960 A0 process critical=power(29%) energy=100
t=11967 A1 deposit critical=power(29%) energy=100
t=12034 A0 deposit critical=power(30%) energy=100
t=12073 A0 process critical=power(31%) energy=100
t=12104 A0 deposit critical=power(31%) energy=100
t=12123 A0 process critical=biofilter(31%) energy=100
t=12161 A0 deposit critical=biofilter(31%) energy=100
t=12189 A1 gather critical=biofilter(31%) energy=100
t=12216 A1 gather critical=biofilter(31%) energy=100
t=12236 A1 gather critical=biofilter(31%) energy=99
t=12262 A1 gather critical=biofilter(31%) energy=99
t=12471 A0 gather critical=thermal(30%) energy=100
t=12509 A0 gather critical=power(30%) energy=99
t=12520 A1 noop critical=power(30%) energy=90
t=12542 A1 process critical=power(30%) energy=93
t=12579 A0 gather critical=power(30%) energy=99
t=12599 A1 deposit critical=power(30%) energy=100
t=12613 A0 gather critical=thermal(30%) energy=98
t=12643 A1 process critical=thermal(30%) energy=100
t=12680 A1 deposit critical=thermal(29%) energy=100
t=12718 A1 process critical=thermal(29%) energy=100
t=12750 A1 deposit critical=thermal(29%) energy=100
t=12766 A1 process critical=thermal(29%) energy=100
t=12821 A1 deposit critical=thermal(29%) energy=100
t=13038 A0 noop critical=thermal(28%) energy=95
t=13084 A1 gather critical=thermal(28%) energy=100
t=13100 A0 process critical=thermal(28%) energy=100
t=13109 A1 gather critical=thermal(28%) energy=99
t=13141 A0 deposit critical=thermal(28%) energy=100
t=13146 A1 gather critical=biofilter(29%) energy=98
t=13161 A0 process critical=biofilter(29%) energy=100
t=13199 A1 gather critical=biofilter(29%) energy=97
t=13236 A0 deposit critical=biofilter(29%) energy=100
t=13287 A0 process critical=biofilter(29%) energy=100
t=13322 A0 deposit critical=biofilter(29%) energy=100
t=13351 A0 process critical=biofilter(29%) energy=100
t=13398 A0 deposit critical=biofilter(29%) energy=100
t=13509 A1 noop critical=biofilter(29%) energy=96
t=13539 A1 process critical=biofilter(29%) energy=100
t=13574 A1 deposit critical=power(29%) energy=100
t=13588 A1 process critical=power(28%) energy=100
t=13630 A1 deposit critical=power(28%) energy=100
t=13664 A1 process critical=power(28%) energy=100
t=13712 A0 gather critical=power(28%) energy=100
t=13734 A1 deposit critical=power(28%) energy=100
t=13748 A0 gather critical=power(27%) energy=99
t=13767 A1 process critical=power(27%) energy=100
t=13813 A0 gather critical=power(27%) energy=99
t=13827 A1 deposit critical=power(27%) energy=100
t=13895 A0 gather critical=power(27%) energy=98
t=14055 A1 gather critical=power(26%) energy=100
t=14077 A1 gather critical=power(25%) energy=100
t=14103 A1 gather critical=power(25%) energy=99
t=14125 A1 gather critical=power(25%) energy=99
t=14277 A0 noop critical=power(24%) energy=91
t=14305 A0 process critical=power(24%) energy=95
t=14342 A0 deposit critical=power(24%) energy=100
t=14357 A0 process critical=power(24%) energy=100
t=14377 A1 noop critical=power(24%) energy=90
t=14387 A1 process critical=power(24%) energy=92
t=14396 A0 deposit critical=power(23%) energy=100
t=14413 A0 process critical=power(23%) energy=100
t=14443 A1 deposit critical=power(23%) energy=100
t=14463 A0 deposit critical=power(26%) energy=100
t=14494 A1 process critical=power(26%) energy=100
t=14538 A0 process critical=power(26%) energy=100
t=14551 A1 deposit critical=power(26%) energy=100
t=14573 A1 process critical=power(26%) energy=100
t=14602 A0 deposit critical=power(26%) energy=100
t=14630 A1 deposit critical=power(26%) energy=100
t=14649 A1 process critical=biofilter(27%) energy=100
t=14693 A1 deposit critical=power(27%) energy=100
t=14824 A0 gather critical=biofilter(26%) energy=100
t=14992 A1 gather critical=power(26%) energy=100
t=15048 A1 gather critical=power(25%) energy=99
t=15069 A0 noop critical=power(25%) energy=92
t=15099 A1 gather critical=power(25%) energy=99
t=15125 A0 process critical=power(25%) energy=100
t=15145 A1 gather critical=power(25%) energy=98
t=15176 A0 deposit critical=power(25%) energy=100
t=15536 A0 gather critical=power(24%) energy=100
t=15561 A1 noop critical=power(24%) energy=93
t=15577 A0 gather critical=power(24%) energy=99
t=15603 A1 process critical=power(24%) energy=99
t=15630 A0 gather critical=power(24%) energy=99
t=15649 A1 deposit critical=power(24%) energy=100
t=15696 A0 gather critical=power(23%) energy=98
t=15713 A1 process critical=power(23%) energy=100
t=15761 A1 deposit critical=power(23%) energy=100
t=15790 A1 process critical=power(23%) energy=100
t=15837 A1 deposit critical=power(23%) energy=100
t=15873 A1 process critical=power(22%) energy=100
t=15906 A1 deposit critical=power(22%) energy=100
t=16122 A0 noop critical=power(21%) energy=95
t=16139 A1 gather critical=power(21%) energy=100
t=16188 A0 process critical=power(20%) energy=100
t=16214 A1 gather critical=power(20%) energy=100
t=16246 A0 deposit critical=power(20%) energy=100
t=16270 A1 gather critical=power(20%) energy=99
t=16305 A0 process critical=power(20%) energy=100
t=16340 A1 gather critical=power(20%) energy=99
t=16359 A0 deposit critical=power(19%) energy=100
t=16382 A0 process critical=power(19%) energy=100
t=16426 A0 deposit critical=power(19%) energy=100
t=16453 A0 process critical=power(19%) energy=100
t=16500 A0 deposit critical=power(19%) energy=100
t=16639 A1 noop critical=power(18%) energy=96
t=16663 A1 process critical=power(18%) energy=99
t=16706 A1 deposit critical=power(17%) energy=100
t=16724 A1 process critical=power(20%) energy=100
t=16743 A0 gather critical=power(20%) energy=100
t=16774 A1 deposit critical=power(20%) energy=100
t=16782 A0 gather critical=power(21%) energy=100
t=16800 A1 process critical=power(21%) energy=100
t=16818 A0 gather critical=power(21%) energy=99
t=16851 A1 deposit critical=power(20%) energy=100
t=16857 A0 gather critical=power(21%) energy=99
t=16880 A1 process critical=power(21%) energy=100
t=16919 A1 deposit critical=power(21%) energy=100
t=17130 A0 noop critical=power(21%) energy=90
t=17164 A1 gather critical=power(20%) energy=100
t=17199 A0 process critical=power(20%) energy=100
t=17233 A1 gather critical=power(20%) energy=100
t=17265 A0 deposit critical=power(20%) energy=100
t=17279 A1 gather critical=power(21%) energy=99
t=17309 A0 process critical=power(21%) energy=100
t=17333 A1 gather critical=power(20%) energy=99
t=17364 A0 deposit critical=power(20%) energy=100
t=17427 A0 process critical=power(21%) energy=100
t=17458 A0 deposit critical=power(21%) energy=100
t=17494 A0 process critical=power(21%) energy=100
t=17548 A0 deposit critical=power(21%) energy=100
t=17627 A1 noop critical=power(22%) energy=92
t=17661 A1 process critical=power(21%) energy=97
t=17724 A1 deposit critical=power(21%) energy=100
t=17756 A1 process critical=biofilter(21%) energy=100
t=17835 A1 deposit critical=biofilter(21%) energy=100
t=17867 A0 gather critical=biofilter(21%) energy=100
t=17885 A1 process critical=biofilter(21%) energy=100
t=17908 A0 gather critical=biofilter(21%) energy=99
t=17956 A1 deposit critical=biofilter(21%) energy=100
t=17991 A0 gather critical=biofilter(21%) energy=99
