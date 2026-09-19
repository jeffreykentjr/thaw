## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k24/s1_a1 controller=heuristic condition=heuristic_L1_k24 config=level1_1x arm=k24 K=24 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=33.75 cv=1.01 dispatches=533 log_steps=459 deposits(bin)=140
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=7821 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=30 B=17 (OBS t=2025) I=100.0
t=3600 20% T=21 P=21 B=30 (OBS t=3508) I=100.0
t=5400 30% T=19 P=29 B=26 (OBS t=5520) I=100.0
t=7200 40% T=26 P=20 B=24 (OBS t=7003) I=100.0
t=9000 50% T=19 P=18 B=28 (OBS t=9008) I=100.0
t=10800 60% T=20 P=13 B=25 (OBS t=11035) I=100.0
t=12600 70% T=19 P=15 B=22 (OBS t=12507) I=100.0
t=14400 80% T=20 P=8 B=19 (OBS t=14508) I=100.0
t=16200 90% T=14 P=8 B=16 (OBS t=16002) I=100.0
t=18000 100% T=11 P=10 B=13 (OBS t=18004) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=698 biofilter first <= 25% (controller critical= readout)
t=822 power first <= 25% (controller critical= readout)
t=9966 power first <= 10% (controller critical= readout)
t=16950 thermal first <= 10% (controller critical= readout)
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1017 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 329t in 5 spans
t=1017-2015 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 258t in 5 spans
t=2015-3312 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 352t in 5 spans
t=3312-4177 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 163t in 3 spans
t=4177-5191 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 289t in 4 spans
t=5191-6173 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 271t in 4 spans
t=6173-7294 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 289t in 5 spans
t=7294-8618 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 256t in 4 spans
t=8618-9498 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 269t in 5 spans
t=9498-10425 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 236t in 4 spans
t=10425-11503 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 307t in 4 spans
t=11503-12514 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 276t in 4 spans
t=12514-13446 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 154t in 4 spans
t=13446-14412 A0.C14 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 318t in 4 spans
t=14412-15359 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 195t in 3 spans
t=15359-16186 A0.C16 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 113t in 4 spans
t=16186-17050 A0.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 90t in 2 spans
t=17050-17974 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 300t in 4 spans
t=17974-18000 A0.C19 Z0>? ?t | ABORTED no gather
t=0-18000 A0 SUMMARY cycles=19 gathers/trip={0: 1, 4: 18} zone_lanes={'T': 28, 'P': 36, 'B/T': 8} mean_cycle=946t idle=4465t (24.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 72, 'noop': 18, 'process': 72, 'deposit': 72}
t=60-1083 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 360t in 5 spans
t=1083-2062 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 272t in 5 spans
t=2062-3341 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 338t in 4 spans
t=3341-3974 A1.C4 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 161t in 2 spans
t=3974-4884 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 178t in 3 spans
t=4884-5865 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 241t in 4 spans
t=5865-6925 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 382t in 5 spans
t=6925-7925 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 203t in 3 spans
t=7925-8449 A1.C9 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 128t in 2 spans
t=8449-9386 A1.C10 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 225t in 3 spans
t=9386-10336 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 266t in 4 spans
t=10336-11467 A1.C12 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 401t in 5 spans
t=11467-12495 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 246t in 3 spans
t=12495-13422 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 186t in 4 spans
t=13422-14324 A1.C15 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 261t in 4 spans
t=14324-14966 A1.C16 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 111t in 3 spans
t=14966-16000 A1.C17 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 224t in 4 spans
t=16000-16848 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 195t in 5 spans
t=16848-17919 A1.C19 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 340t in 5 spans
t=17919-18000 A1.C20 Z0>? ?t | ABORTED no gather
t=0-18000 A1 SUMMARY cycles=20 gathers/trip={0: 1, 1: 2, 2: 1, 4: 16} zone_lanes={'T': 22, 'P': 42, 'B/T': 4} mean_cycle=897t idle=4758t (26.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 68, 'noop': 19, 'process': 68, 'deposit': 68}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=18000 E.2 end of metrics log outcome=win
t=17694-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17694 A0 process critical=thermal(10%) energy=100
t=17712 A1 process critical=thermal(10%) energy=100
t=17738 A0 deposit critical=thermal(9%) energy=100
t=17747 A0 process critical=power(10%) energy=100
t=17783 A1 deposit critical=power(10%) energy=100
t=17809 A0 deposit critical=thermal(10%) energy=100
t=17831 A1 process critical=power(10%) energy=100
t=17850 A0 process critical=power(10%) energy=100
t=17873 A1 deposit critical=power(10%) energy=100
t=17918 A0 deposit critical=power(11%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=45 {'move_to': 2, 'gather': 16, 'noop': 4, 'process': 12, 'deposit': 11} bin_action_starts=36 | per-agent A0:23 A1:22
t=1800-3600 log_steps=39 {'deposit': 13, 'process': 12, 'gather': 12, 'noop': 2} bin_action_starts=31 | per-agent A0:20 A1:19
t=3600-5400 log_steps=45 {'gather': 15, 'noop': 4, 'process': 13, 'deposit': 13} bin_action_starts=36 | per-agent A0:25 A1:20
t=5400-7200 log_steps=47 {'gather': 12, 'noop': 4, 'process': 16, 'deposit': 15} bin_action_starts=34 | per-agent A0:23 A1:24
t=7200-9000 log_steps=37 {'gather': 15, 'deposit': 10, 'noop': 3, 'process': 9} bin_action_starts=33 | per-agent A0:18 A1:19
t=9000-10800 log_steps=52 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=10800-12600 log_steps=44 {'noop': 4, 'process': 16, 'deposit': 16, 'gather': 8} bin_action_starts=30 | per-agent A0:22 A1:22
t=12600-14400 log_steps=52 {'gather': 16, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=40 | per-agent A0:26 A1:26
t=14400-16200 log_steps=47 {'gather': 15, 'noop': 4, 'process': 14, 'deposit': 14} bin_action_starts=37 | per-agent A0:26 A1:21
t=16200-18000 log_steps=51 {'gather': 15, 'noop': 4, 'process': 16, 'deposit': 16} bin_action_starts=39 | per-agent A0:26 A1:25
t=0-18000 critical-lane priority flips per 1000 ticks: 0:2 1000:1 3000:2 4000:1 6000:1 7000:1 8000:2 13000:2 16000:1 17000:3
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 23/140

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=40 A1 move_to critical=thermal(20%) energy=100
t=168 A0 gather critical=thermal(19%) energy=100
t=201 A1 gather critical=thermal(19%) energy=100
t=227 A0 gather critical=thermal(19%) energy=99
t=258 A1 gather critical=thermal(19%) energy=99
t=271 A0 gather critical=thermal(19%) energy=98
t=295 A1 gather critical=thermal(19%) energy=98
t=318 A0 gather critical=thermal(19%) energy=97
t=324 A1 gather critical=thermal(19%) energy=97
t=548 A0 noop critical=thermal(18%) energy=90
t=583 A1 noop critical=thermal(18%) energy=91
t=603 A0 process critical=thermal(18%) energy=98
t=630 A1 process critical=thermal(18%) energy=98
t=666 A0 deposit critical=thermal(18%) energy=100
t=698 A1 deposit critical=biofilter(19%) energy=100
t=724 A0 process critical=biofilter(19%) energy=100
t=735 A1 process critical=biofilter(19%) energy=100
t=764 A0 deposit critical=biofilter(19%) energy=100
t=789 A0 process critical=biofilter(19%) energy=100
t=822 A1 deposit critical=power(18%) energy=100
t=849 A0 deposit critical=power(18%) energy=100
t=886 A1 process critical=power(18%) energy=100
t=909 A0 process critical=power(18%) energy=100
t=935 A1 deposit critical=power(18%) energy=100
t=967 A1 process critical=power(17%) energy=100
t=978 A0 deposit critical=power(17%) energy=100
t=1015 A1 deposit critical=power(17%) energy=100
t=1211 A0 gather critical=power(15%) energy=100
t=1230 A0 gather critical=power(15%) energy=100
t=1263 A1 gather critical=power(15%) energy=100
t=1271 A0 gather critical=power(15%) energy=99
t=1290 A1 gather critical=power(15%) energy=100
t=1329 A0 gather critical=power(14%) energy=99
t=1370 A1 gather critical=power(14%) energy=99
t=1386 A1 gather critical=power(14%) energy=99
t=1617 A0 noop critical=power(12%) energy=92
t=1650 A1 noop critical=power(12%) energy=92
t=1653 A0 process critical=power(12%) energy=97
t=1676 A1 process critical=power(12%) energy=96
t=1688 A0 deposit critical=power(12%) energy=100
t=1710 A0 process critical=power(14%) energy=100
t=1731 A1 deposit critical=power(14%) energy=100
t=1755 A1 process critical=power(17%) energy=100
t=1797 A0 deposit critical=power(17%) energy=100
t=1826 A1 deposit critical=biofilter(17%) energy=100
t=1866 A0 process critical=biofilter(17%) energy=100
t=1888 A1 process critical=biofilter(17%) energy=100
t=1906 A0 deposit critical=biofilter(17%) energy=100
t=1935 A0 process critical=biofilter(17%) energy=100
t=1936 A1 deposit critical=biofilter(17%) energy=100
t=1960 A1 process critical=biofilter(17%) energy=100
t=1986 A0 deposit critical=biofilter(17%) energy=100
t=2025 A1 deposit critical=biofilter(17%) energy=100
t=2274 A0 gather critical=biofilter(16%) energy=100
t=2314 A1 gather critical=biofilter(16%) energy=100
t=2324 A0 gather critical=biofilter(16%) energy=99
t=2336 A1 gather critical=biofilter(16%) energy=99
t=2355 A0 gather critical=biofilter(16%) energy=99
t=2402 A1 gather critical=biofilter(16%) energy=99
t=2434 A0 gather critical=biofilter(16%) energy=98
t=2451 A1 gather critical=biofilter(16%) energy=98
t=2820 A0 noop critical=biofilter(15%) energy=90
t=2843 A1 noop critical=biofilter(15%) energy=92
t=2890 A0 process critical=biofilter(15%) energy=100
t=2912 A1 process critical=biofilter(15%) energy=100
t=2932 A0 deposit critical=biofilter(15%) energy=100
t=2958 A0 process critical=biofilter(17%) energy=100
t=2982 A1 deposit critical=biofilter(17%) energy=100
t=3006 A1 process critical=biofilter(19%) energy=100
t=3021 A0 deposit critical=biofilter(19%) energy=100
t=3058 A0 process critical=biofilter(21%) energy=100
t=3093 A1 deposit critical=biofilter(21%) energy=100
t=3114 A0 deposit critical=thermal(22%) energy=100
t=3142 A1 process critical=thermal(22%) energy=100
t=3174 A0 process critical=thermal(22%) energy=100
t=3210 A1 deposit critical=thermal(22%) energy=100
t=3239 A0 deposit critical=thermal(22%) energy=100
t=3271 A1 process critical=thermal(22%) energy=100
t=3303 A1 deposit critical=thermal(22%) energy=100
t=3464 A0 gather critical=thermal(21%) energy=100
t=3508 A1 gather critical=thermal(21%) energy=100
t=3548 A0 gather critical=power(21%) energy=99
t=3587 A0 gather critical=power(20%) energy=98
t=3604 A0 gather critical=power(20%) energy=97
t=3763 A1 noop critical=power(19%) energy=93
t=3803 A1 process critical=power(19%) energy=99
t=3830 A0 noop critical=power(18%) energy=91
t=3860 A0 process critical=power(18%) energy=95
t=3916 A1 deposit critical=power(18%) energy=100
t=3944 A0 deposit critical=power(17%) energy=100
t=3981 A0 process critical=power(17%) energy=100
t=4022 A0 deposit critical=power(17%) energy=100
t=4034 A0 process critical=power(17%) energy=100
t=4068 A0 deposit critical=power(16%) energy=100
t=4085 A0 process critical=power(16%) energy=100
t=4124 A0 deposit critical=power(16%) energy=100
t=4185 A1 gather critical=power(16%) energy=100
t=4233 A1 gather critical=power(15%) energy=100
t=4252 A1 gather critical=power(15%) energy=99
t=4268 A1 gather critical=power(15%) energy=99
t=4377 A0 gather critical=power(14%) energy=100
t=4401 A0 gather critical=power(14%) energy=100
t=4437 A0 gather critical=power(14%) energy=99
t=4463 A0 gather critical=power(13%) energy=99
t=4548 A1 noop critical=power(13%) energy=91
t=4549 A1 process critical=power(13%) energy=92
t=4587 A1 deposit critical=power(12%) energy=97
t=4633 A1 process critical=power(15%) energy=100
t=4664 A1 deposit critical=power(15%) energy=100
t=4680 A1 process critical=power(18%) energy=100
t=4712 A1 deposit critical=power(17%) energy=100
t=4741 A0 noop critical=power(20%) energy=94
t=4782 A1 process critical=power(20%) energy=100
t=4799 A0 process critical=power(20%) energy=100
t=4826 A1 deposit critical=power(19%) energy=100
t=4899 A0 deposit critical=thermal(22%) energy=100
t=4919 A0 process critical=thermal(22%) energy=100
t=4957 A0 deposit critical=thermal(21%) energy=100
t=4970 A0 process critical=thermal(21%) energy=100
t=5016 A0 deposit critical=thermal(21%) energy=100
t=5042 A0 process critical=thermal(21%) energy=100
t=5065 A1 gather critical=thermal(21%) energy=100
t=5092 A0 deposit critical=thermal(21%) energy=100
t=5126 A1 gather critical=thermal(21%) energy=99
t=5193 A1 gather critical=thermal(21%) energy=98
t=5213 A1 gather critical=thermal(20%) energy=97
t=5353 A0 gather critical=thermal(20%) energy=100
t=5393 A0 gather critical=thermal(20%) energy=99
t=5419 A0 gather critical=thermal(20%) energy=98
t=5462 A1 noop critical=thermal(20%) energy=94
t=5492 A0 gather critical=thermal(19%) energy=97
t=5520 A1 process critical=thermal(19%) energy=100
t=5571 A1 deposit critical=thermal(19%) energy=100
t=5596 A1 process critical=thermal(20%) energy=100
t=5634 A1 deposit critical=thermal(20%) energy=100
t=5648 A1 process critical=thermal(21%) energy=100
t=5699 A1 deposit critical=thermal(21%) energy=100
t=5734 A1 process critical=thermal(21%) energy=100
t=5746 A0 noop critical=thermal(21%) energy=90
t=5794 A0 process critical=thermal(21%) energy=97
t=5811 A1 deposit critical=thermal(21%) energy=100
t=5880 A0 deposit critical=thermal(22%) energy=100
t=5907 A0 process critical=thermal(23%) energy=100
t=5979 A0 deposit critical=thermal(23%) energy=100
t=6014 A0 process critical=thermal(23%) energy=100
t=6043 A1 gather critical=thermal(23%) energy=100
t=6045 A0 deposit critical=thermal(23%) energy=100
t=6060 A0 process critical=thermal(24%) energy=100
t=6098 A1 gather critical=thermal(24%) energy=99
t=6124 A0 deposit critical=thermal(24%) energy=100
t=6137 A1 gather critical=power(24%) energy=98
t=6173 A1 gather critical=power(24%) energy=97
t=6358 A0 gather critical=power(22%) energy=100
t=6403 A1 noop critical=power(22%) energy=91
t=6428 A0 gather critical=power(22%) energy=100
t=6450 A1 process critical=power(21%) energy=98
t=6471 A0 gather critical=power(21%) energy=99
t=6490 A1 deposit critical=power(21%) energy=100
t=6533 A0 gather critical=power(21%) energy=99
t=6574 A1 process critical=power(20%) energy=100
t=6633 A1 deposit critical=power(20%) energy=100
t=6670 A1 process critical=power(20%) energy=100
t=6722 A1 deposit critical=power(19%) energy=100
t=6751 A1 process critical=power(19%) energy=100
t=6820 A1 deposit critical=power(18%) energy=100
t=6865 A0 noop critical=power(18%) energy=95
t=6906 A0 process critical=power(18%) energy=100
t=6952 A0 deposit critical=power(17%) energy=100
t=6984 A0 process critical=power(20%) energy=100
t=7027 A0 deposit critical=power(20%) energy=100
t=7065 A0 process critical=power(23%) energy=100
t=7103 A1 gather critical=power(22%) energy=100
t=7137 A0 deposit critical=power(22%) energy=100
t=7163 A1 gather critical=biofilter(24%) energy=100
t=7187 A0 process critical=biofilter(24%) energy=100
t=7221 A1 gather critical=biofilter(24%) energy=99
t=7244 A0 deposit critical=biofilter(24%) energy=100
t=7257 A1 gather critical=biofilter(23%) energy=99
t=7543 A1 noop critical=biofilter(23%) energy=93
t=7565 A1 process critical=biofilter(23%) energy=97
t=7582 A0 gather critical=biofilter(23%) energy=100
t=7613 A1 deposit critical=biofilter(23%) energy=100
t=7652 A0 gather critical=biofilter(23%) energy=99
t=7673 A1 process critical=biofilter(23%) energy=100
t=7705 A0 gather critical=biofilter(23%) energy=99
t=7737 A1 deposit critical=biofilter(23%) energy=100
t=7766 A0 gather critical=biofilter(23%) energy=98
t=7803 A1 process critical=biofilter(23%) energy=100
t=7840 A1 deposit critical=biofilter(22%) energy=100
t=7850 A1 process critical=biofilter(22%) energy=100
t=7885 A1 deposit critical=biofilter(22%) energy=100
t=8069 A1 gather critical=thermal(22%) energy=100
t=8198 A0 noop critical=thermal(21%) energy=94
t=8222 A0 process critical=thermal(21%) energy=97
t=8271 A1 noop critical=thermal(21%) energy=91
t=8294 A0 deposit critical=thermal(21%) energy=100
t=8333 A1 process critical=thermal(21%) energy=100
t=8365 A0 process critical=thermal(21%) energy=100
t=8384 A1 deposit critical=thermal(21%) energy=100
t=8430 A0 deposit critical=thermal(21%) energy=100
t=8455 A0 process critical=thermal(21%) energy=100
t=8487 A0 deposit critical=thermal(21%) energy=100
t=8523 A0 process critical=thermal(21%) energy=100
t=8567 A0 deposit critical=thermal(21%) energy=100
t=8620 A1 gather critical=thermal(21%) energy=100
t=8650 A1 gather critical=thermal(21%) energy=99
t=8680 A1 gather critical=thermal(20%) energy=98
t=8730 A1 gather critical=power(20%) energy=97
t=8763 A0 gather critical=power(20%) energy=100
t=8815 A0 gather critical=power(20%) energy=99
t=8844 A0 gather critical=power(19%) energy=98
t=8864 A0 gather critical=power(19%) energy=97
t=9008 A1 noop critical=power(18%) energy=93
t=9009 A1 process critical=power(18%) energy=93
t=9044 A1 deposit critical=power(18%) energy=98
t=9051 A1 process critical=power(18%) energy=99
t=9089 A0 noop critical=power(17%) energy=91
t=9107 A1 deposit critical=power(17%) energy=100
t=9134 A0 process critical=power(17%) energy=97
t=9154 A1 process critical=power(17%) energy=100
t=9185 A0 deposit critical=power(17%) energy=100
t=9213 A1 deposit critical=power(16%) energy=100
t=9258 A0 process critical=power(16%) energy=100
t=9277 A1 process critical=power(16%) energy=100
t=9306 A0 deposit critical=power(16%) energy=100
t=9338 A0 process critical=power(15%) energy=100
t=9351 A1 deposit critical=power(15%) energy=100
t=9397 A0 deposit critical=power(15%) energy=100
t=9421 A0 process critical=power(15%) energy=100
t=9464 A0 deposit critical=power(14%) energy=100
t=9569 A1 gather critical=power(13%) energy=100
t=9600 A1 gather critical=power(13%) energy=100
t=9631 A1 gather critical=power(13%) energy=99
t=9661 A1 gather critical=power(13%) energy=99
t=9674 A0 gather critical=power(13%) energy=100
t=9719 A0 gather critical=power(12%) energy=100
t=9743 A0 gather critical=power(12%) energy=99
t=9768 A0 gather critical=power(12%) energy=99
t=9914 A1 noop critical=power(11%) energy=91
t=9930 A1 process critical=power(11%) energy=93
t=9966 A1 deposit critical=power(10%) energy=98
t=9998 A1 process critical=power(13%) energy=100
t=10044 A0 noop critical=power(13%) energy=93
t=10053 A1 deposit critical=power(13%) energy=100
t=10074 A0 process critical=power(14%) energy=97
t=10115 A1 process critical=power(14%) energy=100
t=10143 A0 deposit critical=power(14%) energy=100
t=10168 A0 process critical=power(15%) energy=100
t=10169 A1 deposit critical=power(15%) energy=100
t=10191 A1 process critical=power(16%) energy=100
t=10226 A0 deposit critical=power(15%) energy=100
t=10267 A1 deposit critical=power(16%) energy=100
t=10299 A0 process critical=power(17%) energy=100
t=10332 A0 deposit critical=power(16%) energy=100
t=10334 A0 process critical=power(17%) energy=100
t=10382 A0 deposit critical=power(17%) energy=100
t=10516 A1 gather critical=power(17%) energy=100
t=10544 A1 gather critical=power(17%) energy=100
t=10576 A1 gather critical=power(16%) energy=99
t=10603 A0 gather critical=power(16%) energy=100
t=10642 A1 gather critical=power(16%) energy=99
t=10666 A0 gather critical=power(16%) energy=100
t=10702 A0 gather critical=power(15%) energy=99
t=10725 A0 gather critical=power(15%) energy=99
t=10926 A1 noop critical=power(14%) energy=92
t=10956 A1 process critical=power(13%) energy=97
t=11035 A0 noop critical=power(13%) energy=97
t=11065 A1 deposit critical=power(13%) energy=100
t=11087 A0 process critical=power(14%) energy=100
t=11115 A1 process critical=power(14%) energy=100
t=11130 A0 deposit critical=power(14%) energy=100
t=11138 A0 process critical=power(15%) energy=100
t=11172 A1 deposit critical=power(15%) energy=100
t=11208 A0 deposit critical=power(15%) energy=100
t=11230 A1 process critical=power(16%) energy=100
t=11258 A0 process critical=power(16%) energy=100
t=11270 A1 deposit critical=power(16%) energy=100
t=11299 A1 process critical=power(17%) energy=100
t=11332 A0 deposit critical=power(16%) energy=100
t=11374 A1 deposit critical=power(17%) energy=100
t=11417 A0 process critical=power(18%) energy=100
t=11469 A0 deposit critical=power(17%) energy=100
t=11662 A1 gather critical=power(17%) energy=100
t=11686 A0 gather critical=power(17%) energy=100
t=11708 A1 gather critical=power(16%) energy=100
t=11733 A0 gather critical=power(16%) energy=99
t=11746 A1 gather critical=power(16%) energy=99
t=11758 A0 gather critical=power(16%) energy=98
t=11786 A1 gather critical=power(16%) energy=99
t=11803 A0 gather critical=power(16%) energy=97
t=12063 A1 noop critical=power(14%) energy=92
t=12085 A0 noop critical=power(13%) energy=94
t=12086 A1 process critical=power(13%) energy=96
t=12111 A0 process critical=power(13%) energy=98
t=12137 A1 deposit critical=power(13%) energy=100
t=12146 A1 process critical=power(15%) energy=100
t=12163 A0 deposit critical=power(15%) energy=100
t=12194 A0 process critical=power(15%) energy=100
t=12235 A1 deposit critical=power(14%) energy=100
t=12273 A0 deposit critical=power(15%) energy=100
t=12312 A1 process critical=power(15%) energy=100
t=12349 A0 process critical=power(14%) energy=100
t=12350 A1 deposit critical=power(14%) energy=100
t=12365 A1 process critical=power(15%) energy=100
t=12391 A0 deposit critical=power(15%) energy=100
t=12392 A0 process critical=power(15%) energy=100
t=12425 A1 deposit critical=power(15%) energy=100
t=12460 A0 deposit critical=power(15%) energy=100
t=12675 A1 gather critical=power(14%) energy=100
t=12703 A0 gather critical=power(13%) energy=100
t=12709 A1 gather critical=power(13%) energy=100
t=12741 A0 gather critical=power(13%) energy=100
t=12759 A1 gather critical=power(13%) energy=99
t=12789 A0 gather critical=power(13%) energy=99
t=12823 A1 gather critical=power(12%) energy=99
t=12847 A0 gather critical=power(12%) energy=99
t=13083 A1 noop critical=power(10%) energy=91
t=13096 A1 process critical=power(10%) energy=93
t=13133 A0 noop critical=power(10%) energy=92
t=13158 A1 deposit critical=power(10%) energy=100
t=13172 A0 process critical=power(12%) energy=98
t=13204 A1 process critical=power(11%) energy=100
t=13208 A0 deposit critical=power(11%) energy=100
t=13245 A0 process critical=power(12%) energy=100
t=13252 A1 deposit critical=power(12%) energy=100
t=13266 A1 process critical=power(13%) energy=100
t=13306 A0 deposit critical=power(13%) energy=100
t=13318 A1 deposit critical=power(14%) energy=100
t=13322 A0 process critical=power(14%) energy=100
t=13347 A1 process critical=power(14%) energy=100
t=13360 A0 deposit critical=power(14%) energy=100
t=13371 A0 process critical=power(15%) energy=100
t=13387 A1 deposit critical=power(15%) energy=100
t=13414 A0 deposit critical=thermal(16%) energy=100
t=13568 A1 gather critical=thermal(15%) energy=100
t=13586 A1 gather critical=thermal(15%) energy=99
t=13618 A0 gather critical=thermal(15%) energy=100
t=13636 A1 gather critical=thermal(15%) energy=98
t=13637 A0 gather critical=thermal(15%) energy=99
t=13654 A1 gather critical=thermal(15%) energy=97
t=13676 A0 gather critical=power(15%) energy=98
t=13719 A0 gather critical=power(14%) energy=97
t=13903 A1 noop critical=power(13%) energy=90
t=13923 A1 process critical=power(13%) energy=93
t=13936 A0 noop critical=power(13%) energy=91
t=13954 A0 process critical=power(12%) energy=93
t=13963 A1 deposit critical=power(12%) energy=99
t=13989 A1 process critical=power(12%) energy=100
t=14021 A0 deposit critical=power(12%) energy=100
t=14052 A1 deposit critical=power(12%) energy=100
t=14070 A0 process critical=power(12%) energy=100
t=14114 A1 process critical=power(11%) energy=100
t=14148 A0 deposit critical=power(11%) energy=100
t=14161 A1 deposit critical=power(11%) energy=100
t=14183 A0 process critical=power(11%) energy=100
t=14187 A1 process critical=power(11%) energy=100
t=14243 A0 deposit critical=power(10%) energy=100
t=14282 A1 deposit critical=power(10%) energy=100
t=14301 A0 process critical=power(10%) energy=100
t=14366 A0 deposit critical=power(9%) energy=100
t=14508 A1 gather critical=power(8%) energy=100
t=14539 A1 gather critical=power(8%) energy=100
t=14584 A0 gather critical=power(7%) energy=100
t=14638 A0 gather critical=power(7%) energy=100
t=14656 A0 gather critical=power(7%) energy=99
t=14707 A0 gather critical=power(6%) energy=99
t=14775 A1 noop critical=power(6%) energy=90
t=14807 A1 process critical=power(6%) energy=95
t=14849 A1 deposit critical=power(5%) energy=100
t=14868 A1 process critical=power(8%) energy=100
t=14924 A1 deposit critical=power(8%) energy=100
t=14987 A0 noop critical=power(8%) energy=94
t=15001 A0 process critical=power(8%) energy=96
t=15036 A0 deposit critical=power(8%) energy=100
t=15054 A0 process critical=power(9%) energy=100
t=15113 A0 deposit critical=power(8%) energy=100
t=15152 A0 process critical=power(9%) energy=100
t=15163 A1 gather critical=power(9%) energy=100
t=15202 A0 deposit critical=power(8%) energy=100
t=15227 A1 gather critical=power(9%) energy=100
t=15270 A0 process critical=power(9%) energy=100
t=15292 A1 gather critical=power(9%) energy=99
t=15306 A0 deposit critical=power(9%) energy=100
t=15370 A1 gather critical=power(9%) energy=99
t=15531 A0 gather critical=power(8%) energy=100
t=15549 A0 gather critical=power(8%) energy=100
t=15592 A0 gather critical=power(7%) energy=99
t=15612 A0 gather critical=power(7%) energy=99
t=15623 A1 noop critical=power(7%) energy=92
t=15666 A1 process critical=power(7%) energy=98
t=15740 A1 deposit critical=power(6%) energy=100
t=15774 A1 process critical=power(7%) energy=100
t=15805 A1 deposit critical=power(7%) energy=100
t=15817 A1 process critical=power(8%) energy=100
t=15869 A1 deposit critical=power(7%) energy=100
t=15901 A1 process critical=power(8%) energy=100
t=15931 A0 noop critical=power(8%) energy=90
t=15943 A1 deposit critical=power(8%) energy=100
t=15960 A0 process critical=power(8%) energy=95
t=16002 A0 deposit critical=power(8%) energy=100
t=16016 A0 process critical=power(9%) energy=100
t=16055 A0 deposit critical=power(9%) energy=100
t=16079 A0 process critical=power(9%) energy=100
t=16110 A0 deposit critical=power(9%) energy=100
t=16111 A0 process critical=power(10%) energy=100
t=16165 A0 deposit critical=power(10%) energy=100
t=16177 A1 gather critical=power(11%) energy=100
t=16220 A1 gather critical=power(10%) energy=100
t=16244 A1 gather critical=power(10%) energy=99
t=16261 A1 gather critical=power(10%) energy=99
t=16383 A0 gather critical=power(9%) energy=100
t=16418 A0 gather critical=power(9%) energy=100
t=16446 A0 gather critical=power(9%) energy=99
t=16479 A0 gather critical=power(8%) energy=99
t=16513 A1 noop critical=power(8%) energy=90
t=16553 A1 process critical=power(8%) energy=96
t=16606 A1 deposit critical=power(7%) energy=100
t=16632 A1 process critical=power(9%) energy=100
t=16676 A1 deposit critical=power(9%) energy=100
t=16706 A1 process critical=power(9%) energy=100
t=16758 A1 deposit critical=power(9%) energy=100
t=16769 A1 process critical=power(10%) energy=100
t=16778 A0 noop critical=power(10%) energy=90
t=16793 A0 process critical=power(10%) energy=93
t=16814 A1 deposit critical=power(10%) energy=100
t=16830 A0 deposit critical=power(10%) energy=98
t=16831 A0 process critical=thermal(11%) energy=98
t=16866 A0 deposit critical=thermal(11%) energy=100
t=16916 A0 process critical=thermal(11%) energy=100
t=16950 A0 deposit critical=thermal(10%) energy=100
t=16965 A0 process critical=thermal(10%) energy=100
t=17010 A0 deposit critical=thermal(10%) energy=100
t=17053 A1 gather critical=thermal(10%) energy=100
t=17070 A1 gather critical=thermal(10%) energy=100
t=17104 A1 gather critical=thermal(10%) energy=99
t=17136 A1 gather critical=thermal(10%) energy=99
t=17191 A0 gather critical=thermal(10%) energy=100
t=17223 A0 gather critical=thermal(9%) energy=99
t=17243 A0 gather critical=thermal(9%) energy=98
t=17268 A0 gather critical=thermal(9%) energy=97
t=17439 A1 noop critical=thermal(9%) energy=95
t=17477 A1 process critical=thermal(8%) energy=100
t=17511 A0 noop critical=thermal(8%) energy=93
t=17537 A1 deposit critical=thermal(8%) energy=100
t=17566 A0 process critical=thermal(8%) energy=100
t=17578 A1 process critical=thermal(8%) energy=100
t=17628 A0 deposit critical=thermal(8%) energy=100
t=17666 A1 deposit critical=thermal(10%) energy=100
t=17694 A0 process critical=thermal(10%) energy=100
t=17712 A1 process critical=thermal(10%) energy=100
t=17738 A0 deposit critical=thermal(9%) energy=100
t=17747 A0 process critical=power(10%) energy=100
t=17783 A1 deposit critical=power(10%) energy=100
t=17809 A0 deposit critical=thermal(10%) energy=100
t=17831 A1 process critical=power(10%) energy=100
t=17850 A0 process critical=power(10%) energy=100
t=17873 A1 deposit critical=power(10%) energy=100
t=17918 A0 deposit critical=power(11%) energy=100
