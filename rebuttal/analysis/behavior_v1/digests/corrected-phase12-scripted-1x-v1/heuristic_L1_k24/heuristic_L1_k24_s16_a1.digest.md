## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k24/s16_a1 controller=heuristic condition=heuristic_L1_k24 config=level1_1x arm=k24 K=24 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=35.62 cv=1.06 dispatches=506 log_steps=439 deposits(bin)=133
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=7486 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=24 B=17 (OBS t=2021) I=100.0
t=3600 20% T=21 P=21 B=30 (OBS t=3502) I=100.0
t=5400 30% T=22 P=29 B=26 (OBS t=5513) I=100.0
t=7200 40% T=25 P=23 B=24 (OBS t=7022) I=100.0
t=9000 50% T=41 P=16 B=20 (OBS t=9010) I=100.0
t=10800 60% T=43 P=11 B=27 (OBS t=11022) I=100.0
t=12600 70% T=37 P=10 B=24 (OBS t=12509) I=100.0
t=14400 80% T=29 P=12 B=21 (OBS t=14538) I=100.0
t=16200 90% T=24 P=14 B=18 (OBS t=16000) I=100.0
t=18000 100% T=17 P=16 B=17 (OBS t=18006) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=731 biofilter first <= 25% (controller critical= readout)
t=822 power first <= 25% (controller critical= readout)
t=4924 power first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1100 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 374t in 5 spans
t=1100-2091 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 273t in 5 spans
t=2091-3352 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 253t in 4 spans
t=3352-4303 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 272t in 4 spans
t=4303-5320 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 237t in 4 spans
t=5320-6200 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 248t in 4 spans
t=6200-7267 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 299t in 4 spans
t=7267-8440 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 268t in 5 spans
t=8440-9650 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 440t in 5 spans
t=9650-11013 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 316t in 4 spans
t=11013-12143 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 361t in 5 spans
t=12143-13219 A0.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 313t in 4 spans
t=13219-14193 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 226t in 4 spans
t=14193-15073 A0.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 222t in 4 spans
t=15073-16072 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 329t in 5 spans
t=16072-16925 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 179t in 4 spans
t=16925-17928 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 274t in 4 spans
t=17928-18000 A0.C18 Z0>? ?t | ABORTED no gather
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={0: 1, 4: 17} zone_lanes={'T': 12, 'P': 44, 'B/T': 12} mean_cycle=999t idle=4884t (27.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 68, 'noop': 17, 'process': 68, 'deposit': 68}
t=36-1155 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 403t in 5 spans
t=1155-2140 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 237t in 5 spans
t=2140-3407 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 276t in 4 spans
t=3407-4380 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 272t in 4 spans
t=4380-5468 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 288t in 4 spans
t=5468-6350 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 206t in 3 spans
t=6350-7375 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 325t in 5 spans
t=7375-8595 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 282t in 4 spans
t=8595-9669 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 378t in 5 spans
t=9669-11042 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 329t in 4 spans
t=11042-12166 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 350t in 5 spans
t=12166-13293 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 369t in 5 spans
t=13293-14330 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 295t in 5 spans
t=14330-15268 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 245t in 5 spans
t=15268-16234 A1.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 304t in 5 spans
t=16234-17081 A1.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 122t in 3 spans
t=17081-18000 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x2 | deposit x1 | idle 126t in 2 spans
t=0-18000 A1 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 12, 'P': 40, 'B/T': 16} mean_cycle=1057t idle=4807t (26.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 68, 'noop': 17, 'process': 66, 'deposit': 65}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17598-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17598 A0 process critical=biofilter(16%) energy=100
t=17661 A0 deposit critical=biofilter(16%) energy=100
t=17676 A0 process critical=biofilter(16%) energy=100
t=17724 A0 deposit critical=biofilter(15%) energy=100
t=17756 A0 process critical=biofilter(15%) energy=100
t=17835 A1 noop critical=biofilter(15%) energy=94
t=17867 A0 deposit critical=biofilter(15%) energy=100
t=17885 A1 process critical=biofilter(15%) energy=100
t=17956 A1 deposit critical=biofilter(15%) energy=100
t=17991 A1 process critical=power(16%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=39 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 9, 'deposit': 8} bin_action_starts=33 | per-agent A0:20 A1:19
t=1800-3600 log_steps=45 {'deposit': 16, 'process': 15, 'gather': 12, 'noop': 2} bin_action_starts=33 | per-agent A0:23 A1:22
t=3600-5400 log_steps=47 {'gather': 12, 'noop': 4, 'process': 16, 'deposit': 15} bin_action_starts=35 | per-agent A0:23 A1:24
t=5400-7200 log_steps=48 {'deposit': 14, 'gather': 16, 'noop': 4, 'process': 14} bin_action_starts=37 | per-agent A0:25 A1:23
t=7200-9000 log_steps=39 {'process': 10, 'deposit': 11, 'gather': 16, 'noop': 2} bin_action_starts=34 | per-agent A0:18 A1:21
t=9000-10800 log_steps=38 {'noop': 4, 'process': 14, 'deposit': 12, 'gather': 8} bin_action_starts=26 | per-agent A0:19 A1:19
t=10800-12600 log_steps=40 {'deposit': 12, 'process': 10, 'gather': 16, 'noop': 2} bin_action_starts=34 | per-agent A0:20 A1:20
t=12600-14400 log_steps=46 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 10} bin_action_starts=32 | per-agent A0:24 A1:22
t=14400-16200 log_steps=50 {'gather': 14, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=37 | per-agent A0:24 A1:26
t=16200-18000 log_steps=47 {'gather': 16, 'noop': 4, 'process': 14, 'deposit': 13} bin_action_starts=38 | per-agent A0:26 A1:21
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 3000:2 5000:1 6000:1 7000:2 8000:2 9000:1 10000:1 16000:3 17000:3
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 16/136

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
t=822 A0 deposit critical=power(18%) energy=100
t=868 A1 deposit critical=power(18%) energy=100
t=888 A0 process critical=power(18%) energy=100
t=916 A1 process critical=power(18%) energy=100
t=926 A0 deposit critical=power(18%) energy=100
t=951 A0 process critical=power(17%) energy=100
t=982 A1 deposit critical=power(17%) energy=100
t=1002 A0 deposit critical=power(17%) energy=100
t=1039 A1 process critical=power(17%) energy=100
t=1111 A1 deposit critical=power(16%) energy=100
t=1282 A0 gather critical=power(15%) energy=100
t=1306 A0 gather critical=power(15%) energy=100
t=1352 A0 gather critical=power(14%) energy=99
t=1377 A1 gather critical=power(14%) energy=100
t=1402 A0 gather critical=power(14%) energy=99
t=1438 A1 gather critical=power(14%) energy=100
t=1487 A1 gather critical=power(13%) energy=99
t=1504 A1 gather critical=power(13%) energy=99
t=1678 A0 noop critical=power(12%) energy=90
t=1707 A0 process critical=power(11%) energy=94
t=1763 A1 noop critical=power(11%) energy=90
t=1804 A0 deposit critical=power(11%) energy=100
t=1829 A1 process critical=power(13%) energy=100
t=1858 A0 process critical=power(13%) energy=100
t=1879 A1 deposit critical=power(13%) energy=100
t=1892 A1 process critical=power(16%) energy=100
t=1893 A0 deposit critical=power(16%) energy=100
t=1918 A0 process critical=biofilter(17%) energy=100
t=1935 A1 deposit critical=biofilter(17%) energy=100
t=1953 A1 process critical=biofilter(17%) energy=100
t=1970 A0 deposit critical=biofilter(17%) energy=100
t=1995 A0 process critical=biofilter(17%) energy=100
t=2021 A1 deposit critical=biofilter(17%) energy=100
t=2022 A1 process critical=biofilter(17%) energy=100
t=2042 A0 deposit critical=biofilter(16%) energy=100
t=2099 A1 deposit critical=biofilter(16%) energy=100
t=2363 A0 gather critical=biofilter(16%) energy=100
t=2399 A1 gather critical=biofilter(16%) energy=100
t=2428 A0 gather critical=biofilter(16%) energy=99
t=2456 A1 gather critical=biofilter(16%) energy=99
t=2459 A0 gather critical=biofilter(16%) energy=99
t=2492 A1 gather critical=biofilter(16%) energy=99
t=2518 A0 gather critical=biofilter(16%) energy=98
t=2567 A1 gather critical=biofilter(16%) energy=98
t=2950 A0 noop critical=biofilter(15%) energy=91
t=2959 A0 process critical=biofilter(15%) energy=92
t=2983 A1 noop critical=biofilter(15%) energy=93
t=2991 A1 process critical=biofilter(15%) energy=94
t=3018 A0 deposit critical=biofilter(15%) energy=100
t=3028 A0 process critical=biofilter(17%) energy=100
t=3052 A1 deposit critical=biofilter(17%) energy=100
t=3091 A1 process critical=biofilter(19%) energy=100
t=3123 A0 deposit critical=biofilter(19%) energy=100
t=3138 A1 deposit critical=biofilter(21%) energy=100
t=3145 A0 process critical=thermal(22%) energy=100
t=3164 A1 process critical=thermal(22%) energy=100
t=3200 A0 deposit critical=thermal(22%) energy=100
t=3231 A1 deposit critical=thermal(22%) energy=100
t=3237 A0 process critical=thermal(22%) energy=100
t=3271 A1 process critical=thermal(22%) energy=100
t=3299 A0 deposit critical=thermal(22%) energy=100
t=3373 A1 deposit critical=thermal(21%) energy=100
t=3502 A0 gather critical=thermal(21%) energy=100
t=3535 A0 gather critical=power(21%) energy=99
t=3571 A1 gather critical=power(20%) energy=100
t=3592 A0 gather critical=power(20%) energy=98
t=3613 A1 gather critical=power(20%) energy=99
t=3639 A0 gather critical=power(20%) energy=97
t=3662 A1 gather critical=power(20%) energy=98
t=3700 A1 gather critical=power(19%) energy=97
t=3882 A0 noop critical=power(18%) energy=91
t=3891 A0 process critical=power(18%) energy=92
t=3922 A0 deposit critical=power(18%) energy=97
t=3945 A1 noop critical=power(17%) energy=91
t=3973 A0 process critical=power(17%) energy=100
t=3983 A1 process critical=power(17%) energy=97
t=4010 A0 deposit critical=power(17%) energy=100
t=4050 A0 process critical=power(17%) energy=100
t=4063 A1 deposit critical=power(17%) energy=100
t=4102 A1 process critical=power(16%) energy=100
t=4126 A0 deposit critical=power(16%) energy=100
t=4127 A0 process critical=power(16%) energy=100
t=4153 A1 deposit critical=power(16%) energy=100
t=4179 A1 process critical=power(16%) energy=100
t=4221 A0 deposit critical=power(15%) energy=100
t=4237 A1 deposit critical=power(15%) energy=100
t=4307 A1 process critical=power(15%) energy=100
t=4338 A1 deposit critical=power(14%) energy=100
t=4503 A0 gather critical=power(13%) energy=100
t=4524 A0 gather critical=power(13%) energy=100
t=4552 A1 gather critical=power(13%) energy=100
t=4588 A0 gather critical=power(12%) energy=99
t=4614 A1 gather critical=power(12%) energy=100
t=4643 A0 gather critical=power(12%) energy=99
t=4670 A1 gather critical=power(12%) energy=99
t=4730 A1 gather critical=power(11%) energy=99
t=4924 A0 noop critical=power(10%) energy=91
t=4943 A0 process critical=power(9%) energy=93
t=4988 A0 deposit critical=power(9%) energy=100
t=5017 A1 noop critical=power(12%) energy=93
t=5040 A0 process critical=power(12%) energy=100
t=5052 A1 process critical=power(12%) energy=99
t=5084 A0 deposit critical=power(11%) energy=100
t=5109 A1 deposit critical=power(14%) energy=100
t=5159 A0 process critical=power(17%) energy=100
t=5197 A1 process critical=power(16%) energy=100
t=5203 A0 deposit critical=power(16%) energy=100
t=5238 A0 process critical=power(19%) energy=100
t=5252 A1 deposit critical=power(19%) energy=100
t=5269 A1 process critical=power(22%) energy=100
t=5291 A0 deposit critical=power(22%) energy=100
t=5361 A1 deposit critical=thermal(23%) energy=100
t=5395 A1 process critical=thermal(23%) energy=100
t=5447 A1 deposit critical=thermal(23%) energy=100
t=5487 A0 gather critical=thermal(22%) energy=100
t=5513 A0 gather critical=thermal(22%) energy=99
t=5541 A0 gather critical=thermal(22%) energy=98
t=5577 A0 gather critical=thermal(22%) energy=97
t=5636 A1 gather critical=thermal(22%) energy=100
t=5679 A1 gather critical=thermal(22%) energy=99
t=5700 A1 gather critical=thermal(22%) energy=98
t=5731 A1 gather critical=thermal(22%) energy=97
t=5802 A0 noop critical=thermal(21%) energy=91
t=5812 A0 process critical=thermal(21%) energy=92
t=5864 A0 deposit critical=thermal(21%) energy=99
t=5886 A0 process critical=thermal(22%) energy=100
t=5933 A0 deposit critical=thermal(22%) energy=100
t=5969 A1 noop critical=thermal(23%) energy=93
t=5984 A0 process critical=thermal(23%) energy=100
t=5985 A1 process critical=thermal(23%) energy=96
t=6020 A0 deposit critical=thermal(22%) energy=100
t=6059 A1 deposit critical=thermal(23%) energy=100
t=6074 A0 process critical=thermal(24%) energy=100
t=6093 A1 process critical=thermal(24%) energy=100
t=6125 A0 deposit critical=power(24%) energy=100
t=6159 A1 deposit critical=power(24%) energy=100
t=6220 A1 process critical=power(23%) energy=100
t=6267 A1 deposit critical=power(23%) energy=100
t=6281 A1 process critical=power(23%) energy=100
t=6316 A1 deposit critical=power(23%) energy=100
t=6383 A0 gather critical=power(22%) energy=100
t=6420 A0 gather critical=power(22%) energy=100
t=6464 A0 gather critical=power(21%) energy=99
t=6498 A0 gather critical=power(21%) energy=99
t=6529 A1 gather critical=power(21%) energy=100
t=6565 A1 gather critical=power(21%) energy=100
t=6605 A1 gather critical=power(20%) energy=99
t=6649 A1 gather critical=power(20%) energy=99
t=6808 A0 noop critical=power(19%) energy=95
t=6828 A0 process critical=power(18%) energy=98
t=6873 A0 deposit critical=power(18%) energy=100
t=6910 A1 noop critical=power(21%) energy=93
t=6931 A0 process critical=power(21%) energy=100
t=6963 A1 process critical=power(20%) energy=100
t=6987 A0 deposit critical=power(20%) energy=100
t=7022 A0 process critical=power(23%) energy=100
t=7052 A1 deposit critical=power(23%) energy=100
t=7107 A0 deposit critical=power(23%) energy=100
t=7123 A1 process critical=biofilter(24%) energy=100
t=7158 A0 process critical=biofilter(24%) energy=100
t=7177 A1 deposit critical=biofilter(24%) energy=100
t=7203 A1 process critical=biofilter(24%) energy=100
t=7207 A0 deposit critical=biofilter(24%) energy=100
t=7248 A1 deposit critical=biofilter(24%) energy=100
t=7282 A1 process critical=biofilter(23%) energy=100
t=7340 A1 deposit critical=biofilter(23%) energy=100
t=7527 A0 gather critical=thermal(23%) energy=100
t=7552 A0 gather critical=thermal(23%) energy=99
t=7578 A0 gather critical=thermal(23%) energy=99
t=7602 A0 gather critical=thermal(22%) energy=98
t=7642 A1 gather critical=thermal(22%) energy=100
t=7700 A1 gather critical=thermal(22%) energy=99
t=7730 A1 gather critical=thermal(22%) energy=99
t=7767 A1 gather critical=thermal(22%) energy=98
t=8032 A0 noop critical=thermal(21%) energy=91
t=8064 A0 process critical=thermal(21%) energy=95
t=8108 A0 deposit critical=thermal(21%) energy=100
t=8139 A0 process critical=biofilter(22%) energy=100
t=8162 A1 noop critical=biofilter(22%) energy=92
t=8173 A1 process critical=biofilter(22%) energy=94
t=8181 A0 deposit critical=biofilter(22%) energy=100
t=8223 A0 process critical=biofilter(22%) energy=100
t=8238 A1 deposit critical=biofilter(22%) energy=100
t=8258 A1 process critical=biofilter(22%) energy=100
t=8278 A0 deposit critical=biofilter(22%) energy=100
t=8299 A0 process critical=power(22%) energy=100
t=8351 A1 deposit critical=power(21%) energy=100
t=8396 A0 deposit critical=power(21%) energy=100
t=8407 A1 process critical=power(21%) energy=100
t=8462 A1 deposit critical=power(20%) energy=100
t=8489 A1 process critical=power(20%) energy=100
t=8553 A1 deposit critical=power(20%) energy=100
t=8667 A0 gather critical=power(19%) energy=100
t=8697 A0 gather critical=power(18%) energy=100
t=8742 A0 gather critical=power(18%) energy=99
t=8770 A1 gather critical=power(18%) energy=100
t=8789 A0 gather critical=power(18%) energy=99
t=8799 A1 gather critical=power(18%) energy=100
t=8851 A1 gather critical=power(17%) energy=99
t=8874 A1 gather critical=power(17%) energy=99
t=9070 A0 noop critical=power(15%) energy=93
t=9106 A0 process critical=power(15%) energy=98
t=9151 A1 noop critical=power(15%) energy=93
t=9187 A0 deposit critical=power(15%) energy=100
t=9239 A1 process critical=power(17%) energy=100
t=9265 A0 process critical=power(17%) energy=100
t=9305 A1 deposit critical=power(17%) energy=100
t=9313 A0 deposit critical=power(18%) energy=100
t=9342 A1 process critical=power(19%) energy=100
t=9382 A0 process critical=power(19%) energy=100
t=9400 A1 deposit critical=power(19%) energy=100
t=9427 A1 process critical=power(20%) energy=100
t=9457 A0 deposit critical=power(19%) energy=100
t=9505 A1 deposit critical=biofilter(20%) energy=100
t=9516 A0 process critical=biofilter(20%) energy=100
t=9530 A1 process critical=biofilter(20%) energy=100
t=9564 A0 deposit critical=biofilter(20%) energy=100
t=9600 A1 deposit critical=biofilter(19%) energy=100
t=9920 A0 gather critical=biofilter(19%) energy=100
t=9947 A1 gather critical=biofilter(19%) energy=100
t=9964 A0 gather critical=biofilter(19%) energy=99
t=9987 A1 gather critical=biofilter(19%) energy=99
t=10010 A0 gather critical=biofilter(19%) energy=99
t=10056 A1 gather critical=power(19%) energy=99
t=10084 A0 gather critical=power(18%) energy=98
t=10111 A1 gather critical=power(18%) energy=98
t=10534 A0 noop critical=power(15%) energy=95
t=10567 A1 noop critical=power(15%) energy=96
t=10568 A0 process critical=power(15%) energy=100
t=10573 A1 process critical=power(14%) energy=96
t=10601 A0 deposit critical=power(14%) energy=100
t=10621 A0 process critical=power(14%) energy=100
t=10665 A1 deposit critical=power(14%) energy=100
t=10711 A0 deposit critical=power(13%) energy=100
t=10716 A1 process critical=power(13%) energy=100
t=10734 A0 process critical=power(13%) energy=100
t=10750 A1 deposit critical=power(13%) energy=100
t=10776 A1 process critical=power(13%) energy=100
t=10807 A0 deposit critical=power(13%) energy=100
t=10835 A1 deposit critical=power(12%) energy=100
t=10878 A0 process critical=power(12%) energy=100
t=10890 A1 process critical=power(12%) energy=100
t=10934 A0 deposit critical=power(12%) energy=100
t=10970 A1 deposit critical=power(11%) energy=100
t=11192 A0 gather critical=power(10%) energy=100
t=11246 A1 gather critical=power(9%) energy=100
t=11271 A0 gather critical=power(9%) energy=100
t=11291 A1 gather critical=power(9%) energy=100
t=11319 A0 gather critical=power(9%) energy=99
t=11346 A1 gather critical=power(8%) energy=99
t=11367 A0 gather critical=power(8%) energy=99
t=11385 A1 gather critical=power(8%) energy=99
t=11642 A0 noop critical=power(6%) energy=91
t=11676 A1 noop critical=power(6%) energy=92
t=11698 A0 process critical=power(5%) energy=99
t=11711 A1 process critical=power(5%) energy=97
t=11745 A0 deposit critical=power(5%) energy=100
t=11777 A1 deposit critical=power(8%) energy=100
t=11794 A0 process critical=power(10%) energy=100
t=11818 A1 process critical=power(10%) energy=100
t=11843 A0 deposit critical=power(9%) energy=100
t=11894 A0 process critical=power(10%) energy=100
t=11923 A1 deposit critical=power(10%) energy=100
t=11935 A1 process critical=power(11%) energy=100
t=11960 A0 deposit critical=power(10%) energy=100
t=11967 A0 process critical=power(11%) energy=100
t=11996 A1 deposit critical=power(11%) energy=100
t=12034 A1 process critical=power(12%) energy=100
t=12073 A0 deposit critical=power(11%) energy=100
t=12104 A1 deposit critical=power(12%) energy=100
t=12314 A0 gather critical=power(12%) energy=100
t=12348 A1 gather critical=power(11%) energy=100
t=12379 A0 gather critical=power(11%) energy=100
t=12391 A1 gather critical=power(11%) energy=100
t=12435 A0 gather critical=power(11%) energy=99
t=12471 A1 gather critical=power(10%) energy=99
t=12484 A0 gather critical=power(10%) energy=99
t=12509 A1 gather critical=power(10%) energy=99
t=12750 A0 noop critical=power(8%) energy=91
t=12766 A0 process critical=power(8%) energy=93
t=12784 A1 noop critical=power(8%) energy=93
t=12821 A1 process critical=power(7%) energy=98
t=12865 A0 deposit critical=power(7%) energy=100
t=12883 A1 deposit critical=power(9%) energy=100
t=12905 A0 process critical=power(10%) energy=100
t=12920 A1 process critical=power(10%) energy=100
t=12942 A0 deposit critical=power(10%) energy=100
t=12962 A0 process critical=power(10%) energy=100
t=13000 A1 deposit critical=power(10%) energy=100
t=13038 A0 deposit critical=power(11%) energy=100
t=13084 A1 process critical=power(11%) energy=100
t=13100 A0 process critical=power(11%) energy=100
t=13141 A1 deposit critical=power(11%) energy=100
t=13146 A0 deposit critical=power(12%) energy=100
t=13161 A1 process critical=power(13%) energy=100
t=13236 A1 deposit critical=power(12%) energy=100
t=13398 A0 gather critical=power(12%) energy=100
t=13442 A0 gather critical=power(12%) energy=100
t=13460 A0 gather critical=power(11%) energy=99
t=13509 A1 gather critical=power(11%) energy=100
t=13539 A0 gather critical=power(11%) energy=99
t=13560 A1 gather critical=power(11%) energy=100
t=13588 A1 gather critical=power(10%) energy=99
t=13630 A1 gather critical=power(10%) energy=99
t=13813 A0 noop critical=power(9%) energy=94
t=13827 A0 process critical=power(8%) energy=96
t=13861 A0 deposit critical=power(8%) energy=100
t=13895 A1 noop critical=power(10%) energy=91
t=13919 A0 process critical=power(10%) energy=100
t=13953 A1 process critical=power(9%) energy=99
t=13975 A0 deposit critical=power(9%) energy=100
t=13996 A0 process critical=power(10%) energy=100
t=14018 A1 deposit critical=power(10%) energy=100
t=14055 A1 process critical=power(11%) energy=100
t=14077 A0 deposit critical=power(10%) energy=100
t=14078 A0 process critical=power(11%) energy=100
t=14103 A1 deposit critical=power(11%) energy=100
t=14125 A1 process critical=power(12%) energy=100
t=14150 A0 deposit critical=power(12%) energy=100
t=14199 A1 deposit critical=power(12%) energy=100
t=14247 A1 process critical=power(13%) energy=100
t=14305 A1 deposit critical=power(13%) energy=100
t=14377 A0 gather critical=power(13%) energy=100
t=14396 A0 gather critical=power(13%) energy=100
t=14413 A0 gather critical=power(13%) energy=99
t=14443 A0 gather critical=power(13%) energy=99
t=14538 A1 gather critical=power(12%) energy=100
t=14573 A1 gather critical=power(11%) energy=100
t=14602 A1 gather critical=power(11%) energy=99
t=14630 A1 gather critical=power(11%) energy=99
t=14693 A0 noop critical=power(11%) energy=91
t=14711 A0 process critical=power(10%) energy=93
t=14772 A0 deposit critical=power(10%) energy=100
t=14778 A0 process critical=power(12%) energy=100
t=14824 A0 deposit critical=power(11%) energy=100
t=14840 A0 process critical=power(12%) energy=100
t=14883 A1 noop critical=power(12%) energy=91
t=14898 A0 deposit critical=power(12%) energy=100
t=14909 A1 process critical=power(13%) energy=95
t=14927 A0 process critical=power(13%) energy=100
t=14967 A1 deposit critical=power(12%) energy=100
t=14992 A0 deposit critical=power(13%) energy=100
t=15048 A1 process critical=power(14%) energy=100
t=15099 A1 deposit critical=power(13%) energy=100
t=15125 A1 process critical=power(14%) energy=100
t=15176 A1 deposit critical=power(14%) energy=100
t=15188 A1 process critical=power(15%) energy=100
t=15223 A1 deposit critical=power(14%) energy=100
t=15266 A0 gather critical=power(15%) energy=100
t=15287 A0 gather critical=power(15%) energy=100
t=15306 A0 gather critical=power(15%) energy=99
t=15331 A0 gather critical=power(14%) energy=99
t=15447 A1 gather critical=power(13%) energy=100
t=15466 A1 gather critical=power(13%) energy=100
t=15488 A1 gather critical=power(13%) energy=99
t=15536 A1 gather critical=power(13%) energy=99
t=15603 A0 noop critical=power(12%) energy=94
t=15630 A0 process critical=power(12%) energy=98
t=15696 A0 deposit critical=power(12%) energy=100
t=15713 A0 process critical=power(13%) energy=100
t=15761 A0 deposit critical=power(13%) energy=100
t=15790 A1 noop critical=power(14%) energy=91
t=15809 A0 process critical=power(14%) energy=100
t=15837 A1 process critical=power(13%) energy=98
t=15873 A0 deposit critical=power(13%) energy=100
t=15906 A1 deposit critical=power(14%) energy=100
t=15931 A0 process critical=power(15%) energy=100
t=15956 A1 process critical=power(14%) energy=100
t=16000 A0 deposit critical=power(14%) energy=100
t=16029 A1 deposit critical=power(15%) energy=100
t=16075 A1 process critical=power(15%) energy=100
t=16122 A1 deposit critical=power(15%) energy=100
t=16139 A1 process critical=power(16%) energy=100
t=16188 A1 deposit critical=power(16%) energy=100
t=16246 A0 gather critical=power(16%) energy=100
t=16270 A0 gather critical=power(16%) energy=100
t=16305 A0 gather critical=power(16%) energy=99
t=16340 A0 gather critical=power(15%) energy=99
t=16426 A1 gather critical=power(15%) energy=100
t=16453 A1 gather critical=power(14%) energy=100
t=16477 A1 gather critical=power(14%) energy=99
t=16500 A1 gather critical=power(14%) energy=99
t=16599 A0 noop critical=power(13%) energy=92
t=16639 A0 process critical=power(13%) energy=98
t=16686 A0 deposit critical=power(13%) energy=100
t=16706 A0 process critical=power(14%) energy=100
t=16743 A0 deposit critical=power(14%) energy=100
t=16774 A1 noop critical=power(15%) energy=94
t=16782 A0 process critical=power(15%) energy=100
t=16800 A1 process critical=power(15%) energy=98
t=16818 A0 deposit critical=power(15%) energy=100
t=16819 A0 process critical=power(16%) energy=100
t=16851 A1 deposit critical=power(15%) energy=100
t=16857 A0 deposit critical=power(16%) energy=100
t=16880 A1 process critical=biofilter(17%) energy=100
t=16919 A1 deposit critical=power(17%) energy=100
t=16932 A1 process critical=biofilter(17%) energy=100
t=16986 A1 deposit critical=biofilter(17%) energy=100
t=17008 A1 process critical=biofilter(17%) energy=100
t=17039 A1 deposit critical=biofilter(17%) energy=100
t=17118 A0 gather critical=biofilter(16%) energy=100
t=17164 A0 gather critical=biofilter(16%) energy=100
t=17199 A0 gather critical=biofilter(16%) energy=99
t=17233 A0 gather critical=biofilter(16%) energy=99
t=17333 A1 gather critical=biofilter(16%) energy=100
t=17364 A1 gather critical=biofilter(16%) energy=99
t=17386 A1 gather critical=power(16%) energy=99
t=17427 A1 gather critical=power(16%) energy=98
t=17494 A0 noop critical=power(15%) energy=91
t=17548 A0 process critical=power(15%) energy=99
t=17588 A0 deposit critical=power(14%) energy=100
t=17598 A0 process critical=biofilter(16%) energy=100
t=17661 A0 deposit critical=biofilter(16%) energy=100
t=17676 A0 process critical=biofilter(16%) energy=100
t=17724 A0 deposit critical=biofilter(15%) energy=100
t=17756 A0 process critical=biofilter(15%) energy=100
t=17835 A1 noop critical=biofilter(15%) energy=94
t=17867 A0 deposit critical=biofilter(15%) energy=100
t=17885 A1 process critical=biofilter(15%) energy=100
t=17956 A1 deposit critical=biofilter(15%) energy=100
t=17991 A1 process critical=power(16%) energy=100
