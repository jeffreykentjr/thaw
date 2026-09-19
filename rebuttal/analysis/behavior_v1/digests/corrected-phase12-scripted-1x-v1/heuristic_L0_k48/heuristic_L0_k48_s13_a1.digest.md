## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k48/s13_a1 controller=heuristic condition=heuristic_L0_k48 config=level0_1x arm=k48 K=48 jitter_cv=0.5 seed=13
t=0-18000 outcome=win survival=18000/18000 realized_gap=56.11 cv=0.62 dispatches=321 log_steps=279 deposits(bin)=83
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=5225 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=16 (OBS t=2031) I=100.0
t=3600 20% T=21 P=27 B=14 (OBS t=3509) I=100.0
t=5400 30% T=13 P=15 B=22 (OBS t=5560) I=100.0
t=7200 40% T=14 P=6 B=24 (OBS t=7056) I=100.0
t=9000 50% T=10 P=12 B=20 (OBS t=9006) I=45.1
t=10800 60% T=12 P=9 B=17 (OBS t=11003) I=45.1
t=12600 70% T=6 P=20 B=14 (OBS t=12502) I=45.1
t=14400 80% T=8 P=8 B=11 (OBS t=14523) I=45.1
t=16200 90% T=10 P=2 B=8 (OBS t=16014) I=42.1
t=18000 100% T=3 P=5 B=5 (OBS t=18035) I=42.1
t=1 thermal first <= 25% (controller critical= readout)
t=1181 power first <= 25% (controller critical= readout)
t=2520 power first <= 10% (controller critical= readout)
t=3038 biofilter first <= 25% (controller critical= readout)
t=7924 power first <= 0% (controller critical= readout)
t=9006 thermal first <= 10% (controller critical= readout)
t=7968 integrity first < 100 (99.90)
t=15863 integrity floor 42.10
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1632 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 730t in 5 spans
t=1632-3453 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 793t in 5 spans
t=3453-5776 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 1008t in 5 spans (long: t=5227-5499)
t=5776-7425 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 854t in 5 spans
t=7425-9210 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 678t in 5 spans
t=9210-10593 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 712t in 5 spans
t=10593-12354 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 792t in 5 spans (long: t=12070-12335)
t=12354-13727 A0.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 669t in 5 spans
t=13727-15118 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 497t in 5 spans
t=15118-16506 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 596t in 5 spans (long: t=16200-16487)
t=16506-18000 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x3 | idle 313t in 4 spans
t=0-18000 A0 SUMMARY cycles=11 gathers/trip={4: 11} zone_lanes={'T': 20, 'P': 20, 'B/T': 4} mean_cycle=1634t idle=7642t (42.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 44, 'noop': 11, 'process': 44, 'deposit': 43}
t=67-1742 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 723t in 5 spans
t=1742-3492 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 803t in 5 spans (long: t=2920-3173)
t=3492-5837 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 990t in 5 spans (long: t=5284-5561)
t=5837-7458 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 814t in 5 spans
t=7458-9352 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 838t in 5 spans
t=9352-10797 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 598t in 5 spans
t=10797-12464 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 758t in 5 spans
t=12464-14021 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 768t in 5 spans
t=14021-15446 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 508t in 5 spans
t=15446-17231 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 814t in 5 spans
t=17231-18000 A1.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t
t=0-18000 A1 SUMMARY cycles=11 gathers/trip={4: 11} zone_lanes={'T': 24, 'P': 16, 'B/T': 4} mean_cycle=1630t idle=7661t (42.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 44, 'noop': 11, 'process': 40, 'deposit': 40}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=7924 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=7968-8516 E.3 integrity 100.0->45.1 (declining)
t=15834-15863 E.4 integrity 45.1->42.1 (declining)
t=18000 E.5 end of metrics log outcome=win
t=17553-18000 TERMINAL SEGMENT (last 10 logged steps):
t=17553 A0 noop critical=power(4%) energy=99
t=17612 A1 gather critical=power(3%) energy=97
t=17631 A0 process critical=power(3%) energy=100
t=17727 A0 deposit critical=power(3%) energy=100
t=17760 A0 process critical=thermal(3%) energy=100
t=17801 A0 deposit critical=thermal(3%) energy=100
t=17825 A0 process critical=thermal(3%) energy=100
t=17857 A0 deposit critical=thermal(3%) energy=100
t=17914 A1 noop critical=thermal(3%) energy=97
t=17956 A0 process critical=thermal(3%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=28 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=22 | per-agent A0:14 A1:14
t=1800-3600 log_steps=26 {'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:13 A1:13
t=3600-5400 log_steps=21 {'gather': 8, 'noop': 2, 'process': 6, 'deposit': 5} bin_action_starts=16 | per-agent A0:11 A1:10
t=5400-7200 log_steps=28 {'deposit': 9, 'process': 9, 'gather': 8, 'noop': 2} bin_action_starts=21 | per-agent A0:14 A1:14
t=7200-9000 log_steps=24 {'process': 7, 'deposit': 7, 'gather': 8, 'noop': 2} bin_action_starts=19 | per-agent A0:12 A1:12
t=9000-10800 log_steps=31 {'deposit': 11, 'process': 10, 'gather': 8, 'noop': 2} bin_action_starts=24 | per-agent A0:15 A1:16
t=10800-12600 log_steps=29 {'gather': 11, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=23 | per-agent A0:16 A1:13
t=12600-14400 log_steps=30 {'gather': 12, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=24 | per-agent A0:14 A1:16
t=14400-16200 log_steps=35 {'gather': 9, 'noop': 3, 'process': 12, 'deposit': 11} bin_action_starts=26 | per-agent A0:21 A1:14
t=16200-18000 log_steps=27 {'noop': 3, 'deposit': 8, 'process': 8, 'gather': 8} bin_action_starts=20 | per-agent A0:13 A1:14
t=0-18000 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 4000:1 6000:1 9000:1 10000:1 11000:1 14000:1 16000:2 17000:3
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 6/88

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=47 A1 move_to critical=thermal(20%) energy=100
t=165 A0 gather critical=thermal(19%) energy=100
t=220 A1 gather critical=thermal(19%) energy=100
t=284 A0 gather critical=thermal(19%) energy=99
t=342 A1 gather critical=thermal(19%) energy=99
t=404 A0 gather critical=thermal(18%) energy=98
t=451 A1 gather critical=thermal(18%) energy=98
t=486 A0 gather critical=thermal(18%) energy=97
t=518 A1 gather critical=thermal(18%) energy=97
t=762 A0 noop critical=thermal(17%) energy=91
t=829 A0 process critical=thermal(17%) energy=100
t=879 A1 noop critical=thermal(17%) energy=100
t=956 A0 deposit critical=thermal(16%) energy=100
t=1043 A1 process critical=thermal(18%) energy=100
t=1107 A0 process critical=thermal(18%) energy=100
t=1115 A1 deposit critical=thermal(18%) energy=100
t=1181 A1 process critical=power(18%) energy=100
t=1194 A0 deposit critical=power(18%) energy=100
t=1283 A0 process critical=power(17%) energy=100
t=1318 A1 deposit critical=power(17%) energy=100
t=1364 A0 deposit critical=power(17%) energy=100
t=1459 A1 process critical=power(16%) energy=100
t=1467 A0 process critical=power(16%) energy=100
t=1518 A1 deposit critical=power(16%) energy=100
t=1543 A0 deposit critical=power(16%) energy=100
t=1581 A1 process critical=power(15%) energy=100
t=1679 A1 deposit critical=power(15%) energy=100
t=1847 A0 gather critical=power(14%) energy=100
t=1941 A1 gather critical=power(13%) energy=100
t=1986 A0 gather critical=power(13%) energy=100
t=1996 A1 gather critical=power(13%) energy=100
t=2031 A0 gather critical=power(13%) energy=99
t=2103 A1 gather critical=power(12%) energy=99
t=2178 A0 gather critical=power(12%) energy=99
t=2212 A1 gather critical=power(11%) energy=99
t=2520 A0 noop critical=power(10%) energy=94
t=2549 A1 noop critical=power(9%) energy=90
t=2582 A0 process critical=power(9%) energy=100
t=2649 A1 process critical=power(9%) energy=100
t=2717 A0 deposit critical=power(8%) energy=100
t=2767 A1 deposit critical=power(11%) energy=100
t=2833 A0 process critical=power(14%) energy=100
t=2889 A1 process critical=power(13%) energy=100
t=2959 A0 deposit critical=power(13%) energy=100
t=3038 A1 deposit critical=biofilter(15%) energy=100
t=3101 A0 process critical=biofilter(15%) energy=100
t=3172 A1 process critical=biofilter(15%) energy=100
t=3213 A0 deposit critical=biofilter(14%) energy=100
t=3250 A1 deposit critical=biofilter(14%) energy=100
t=3251 A0 process critical=biofilter(14%) energy=100
t=3312 A1 process critical=biofilter(14%) energy=100
t=3364 A0 deposit critical=biofilter(14%) energy=100
t=3428 A1 deposit critical=biofilter(14%) energy=100
t=3752 A0 gather critical=biofilter(14%) energy=100
t=3845 A1 gather critical=biofilter(13%) energy=100
t=3866 A0 gather critical=biofilter(13%) energy=99
t=3941 A1 gather critical=biofilter(13%) energy=99
t=4031 A0 gather critical=biofilter(13%) energy=99
t=4128 A1 gather critical=biofilter(13%) energy=99
t=4145 A0 gather critical=biofilter(13%) energy=98
t=4170 A1 gather critical=biofilter(13%) energy=98
t=4628 A0 noop critical=biofilter(12%) energy=98
t=4707 A1 noop critical=biofilter(12%) energy=98
t=4768 A0 process critical=biofilter(12%) energy=100
t=4827 A1 process critical=biofilter(12%) energy=100
t=4906 A0 deposit critical=biofilter(12%) energy=100
t=4969 A1 deposit critical=biofilter(13%) energy=100
t=4989 A0 process critical=thermal(15%) energy=100
t=5027 A1 process critical=thermal(15%) energy=100
t=5100 A0 deposit critical=thermal(15%) energy=100
t=5154 A1 deposit critical=thermal(15%) energy=100
t=5196 A0 process critical=thermal(15%) energy=100
t=5253 A1 process critical=thermal(14%) energy=100
t=5385 A0 deposit critical=thermal(14%) energy=100
t=5435 A1 deposit critical=thermal(14%) energy=100
t=5498 A0 process critical=thermal(13%) energy=100
t=5560 A1 process critical=thermal(13%) energy=100
t=5604 A0 deposit critical=thermal(13%) energy=100
t=5684 A1 deposit critical=thermal(13%) energy=100
t=5917 A0 gather critical=thermal(12%) energy=100
t=5987 A1 gather critical=thermal(12%) energy=100
t=6036 A0 gather critical=thermal(11%) energy=99
t=6037 A1 gather critical=thermal(11%) energy=99
t=6086 A0 gather critical=thermal(11%) energy=98
t=6107 A1 gather critical=thermal(11%) energy=98
t=6152 A0 gather critical=thermal(11%) energy=97
t=6190 A1 gather critical=thermal(11%) energy=97
t=6431 A0 noop critical=power(9%) energy=93
t=6458 A0 process critical=power(9%) energy=97
t=6504 A1 noop critical=power(9%) energy=92
t=6588 A0 deposit critical=power(8%) energy=100
t=6647 A1 process critical=power(8%) energy=100
t=6680 A0 process critical=power(8%) energy=100
t=6709 A1 deposit critical=power(8%) energy=100
t=6745 A1 process critical=power(8%) energy=100
t=6794 A0 deposit critical=power(7%) energy=100
t=6862 A1 deposit critical=power(7%) energy=100
t=6916 A0 process critical=power(6%) energy=100
t=6985 A1 process critical=power(6%) energy=100
t=7056 A0 deposit critical=power(6%) energy=100
t=7110 A1 deposit critical=power(5%) energy=100
t=7193 A0 process critical=power(5%) energy=100
t=7262 A1 process critical=power(4%) energy=100
t=7308 A0 deposit critical=power(4%) energy=100
t=7355 A1 deposit critical=power(4%) energy=100
t=7611 A0 gather critical=power(2%) energy=100
t=7647 A1 gather critical=power(2%) energy=100
t=7700 A0 gather critical=power(2%) energy=100
t=7756 A1 gather critical=power(1%) energy=100
t=7795 A0 gather critical=power(1%) energy=99
t=7851 A1 gather critical=power(1%) energy=99
t=7884 A0 gather critical=power(1%) energy=99
t=7924 A1 gather critical=power(0%) energy=99
t=8304 A0 noop critical=power(0%) energy=100
t=8305 A1 noop critical=power(0%) energy=94
t=8382 A0 process critical=power(0%) energy=100
t=8438 A1 process critical=power(0%) energy=100
t=8516 A0 deposit critical=power(0%) energy=100
t=8595 A1 deposit critical=power(3%) energy=100
t=8621 A0 process critical=power(5%) energy=100
t=8715 A1 process critical=power(5%) energy=100
t=8751 A0 deposit critical=power(5%) energy=100
t=8796 A1 deposit critical=power(7%) energy=100
t=8862 A0 process critical=power(10%) energy=100
t=8911 A1 process critical=power(10%) energy=100
t=8968 A0 deposit critical=power(9%) energy=100
t=9006 A1 deposit critical=thermal(10%) energy=100
t=9031 A0 process critical=thermal(10%) energy=100
t=9082 A1 process critical=thermal(10%) energy=100
t=9106 A0 deposit critical=thermal(10%) energy=100
t=9247 A1 deposit critical=thermal(9%) energy=100
t=9352 A0 gather critical=thermal(9%) energy=100
t=9395 A0 gather critical=thermal(9%) energy=99
t=9414 A0 gather critical=thermal(9%) energy=98
t=9473 A0 gather critical=thermal(8%) energy=97
t=9562 A1 gather critical=thermal(8%) energy=100
t=9603 A1 gather critical=thermal(8%) energy=99
t=9670 A1 gather critical=thermal(8%) energy=98
t=9741 A0 noop critical=thermal(7%) energy=96
t=9800 A1 gather critical=thermal(7%) energy=97
t=9821 A0 process critical=thermal(7%) energy=100
t=9956 A0 deposit critical=thermal(7%) energy=100
t=10001 A0 process critical=thermal(8%) energy=100
t=10059 A1 noop critical=thermal(8%) energy=92
t=10113 A0 deposit critical=thermal(8%) energy=100
t=10163 A1 process critical=thermal(9%) energy=100
t=10209 A0 process critical=thermal(9%) energy=100
t=10246 A1 deposit critical=thermal(9%) energy=100
t=10284 A0 deposit critical=thermal(9%) energy=100
t=10285 A1 process critical=thermal(10%) energy=100
t=10377 A0 process critical=thermal(10%) energy=100
t=10425 A1 deposit critical=thermal(10%) energy=100
t=10443 A0 deposit critical=thermal(11%) energy=100
t=10506 A1 process critical=thermal(12%) energy=100
t=10588 A1 deposit critical=power(11%) energy=100
t=10626 A1 process critical=power(11%) energy=100
t=10713 A1 deposit critical=power(10%) energy=100
t=10838 A0 gather critical=power(10%) energy=100
t=10913 A0 gather critical=power(9%) energy=100
t=10960 A0 gather critical=power(9%) energy=99
t=11003 A1 gather critical=power(9%) energy=100
t=11093 A0 gather critical=power(8%) energy=99
t=11139 A1 gather critical=power(8%) energy=100
t=11254 A1 gather critical=power(7%) energy=99
t=11305 A1 gather critical=power(7%) energy=99
t=11422 A0 noop critical=power(6%) energy=91
t=11471 A0 process critical=power(6%) energy=99
t=11566 A1 noop critical=power(5%) energy=92
t=11629 A0 deposit critical=power(5%) energy=100
t=11657 A1 process critical=power(8%) energy=100
t=11746 A0 process critical=power(7%) energy=100
t=11792 A1 deposit critical=power(7%) energy=100
t=11821 A0 deposit critical=thermal(9%) energy=100
t=11871 A1 process critical=thermal(8%) energy=100
t=11872 A0 process critical=thermal(8%) energy=100
t=11933 A1 deposit critical=thermal(8%) energy=100
t=11966 A0 deposit critical=thermal(8%) energy=100
t=12010 A1 process critical=thermal(8%) energy=100
t=12039 A0 process critical=thermal(8%) energy=100
t=12106 A1 deposit critical=thermal(8%) energy=100
t=12165 A0 deposit critical=thermal(7%) energy=100
t=12242 A1 process critical=thermal(7%) energy=100
t=12391 A1 deposit critical=thermal(7%) energy=100
t=12502 A0 gather critical=thermal(6%) energy=100
t=12533 A0 gather critical=thermal(6%) energy=99
t=12570 A0 gather critical=thermal(6%) energy=98
t=12639 A1 gather critical=thermal(6%) energy=100
t=12668 A0 gather critical=thermal(5%) energy=97
t=12671 A1 gather critical=thermal(5%) energy=99
t=12770 A1 gather critical=thermal(5%) energy=98
t=12857 A1 gather critical=thermal(5%) energy=97
t=12918 A0 noop critical=thermal(5%) energy=92
t=12971 A0 process critical=thermal(4%) energy=99
t=13018 A0 deposit critical=thermal(4%) energy=100
t=13075 A0 process critical=thermal(6%) energy=100
t=13113 A1 noop critical=thermal(6%) energy=94
t=13168 A0 deposit critical=thermal(6%) energy=100
t=13204 A1 process critical=thermal(6%) energy=100
t=13279 A0 process critical=thermal(6%) energy=100
t=13336 A1 deposit critical=thermal(6%) energy=100
t=13401 A0 deposit critical=thermal(7%) energy=100
t=13441 A1 process critical=thermal(8%) energy=100
t=13456 A0 process critical=thermal(8%) energy=100
t=13507 A1 deposit critical=thermal(7%) energy=100
t=13556 A0 deposit critical=thermal(8%) energy=100
t=13633 A1 process critical=thermal(9%) energy=100
t=13757 A1 deposit critical=thermal(8%) energy=100
t=13806 A1 process critical=thermal(9%) energy=100
t=13881 A0 gather critical=thermal(9%) energy=100
t=13937 A1 deposit critical=thermal(9%) energy=100
t=13977 A0 gather critical=thermal(10%) energy=99
t=14083 A0 gather critical=thermal(9%) energy=98
t=14111 A0 gather critical=thermal(9%) energy=97
t=14202 A1 gather critical=thermal(9%) energy=100
t=14369 A1 gather critical=thermal(8%) energy=99
t=14399 A1 gather critical=thermal(8%) energy=98
t=14465 A1 gather critical=thermal(8%) energy=97
t=14481 A0 noop critical=thermal(8%) energy=91
t=14536 A0 process critical=thermal(7%) energy=99
t=14568 A0 deposit critical=thermal(7%) energy=100
t=14606 A0 process critical=power(8%) energy=100
t=14680 A0 deposit critical=power(7%) energy=100
t=14757 A0 process critical=power(7%) energy=100
t=14798 A1 noop critical=power(6%) energy=100
t=14841 A0 deposit critical=power(6%) energy=100
t=14868 A1 process critical=power(6%) energy=100
t=14890 A0 process critical=power(6%) energy=100
t=14942 A1 deposit critical=power(5%) energy=100
t=15007 A0 deposit critical=power(5%) energy=100
t=15039 A1 process critical=power(5%) energy=100
t=15120 A1 deposit critical=power(4%) energy=100
t=15146 A1 process critical=power(4%) energy=100
t=15183 A1 deposit critical=power(4%) energy=100
t=15255 A1 process critical=power(4%) energy=100
t=15292 A0 gather critical=power(3%) energy=100
t=15361 A1 deposit critical=power(3%) energy=100
t=15403 A0 gather critical=power(3%) energy=100
t=15427 A0 gather critical=power(2%) energy=99
t=15466 A0 gather critical=power(2%) energy=99
t=15626 A1 gather critical=power(1%) energy=100
t=15707 A1 gather critical=power(1%) energy=100
t=15770 A0 noop critical=power(0%) energy=98
t=15771 A1 gather critical=power(0%) energy=99
t=15796 A0 process critical=power(0%) energy=100
t=15852 A1 gather critical=power(0%) energy=99
t=15863 A0 deposit critical=power(0%) energy=100
t=15895 A0 process critical=power(3%) energy=100
t=16014 A0 deposit critical=power(2%) energy=100
t=16075 A0 process critical=power(5%) energy=100
t=16140 A0 deposit critical=power(4%) energy=100
t=16169 A0 process critical=power(7%) energy=100
t=16277 A1 noop critical=power(6%) energy=100
t=16340 A0 deposit critical=power(6%) energy=100
t=16442 A1 process critical=power(6%) energy=100
t=16550 A1 deposit critical=power(6%) energy=100
t=16608 A1 process critical=power(6%) energy=100
t=16654 A1 deposit critical=power(6%) energy=100
t=16712 A1 process critical=power(7%) energy=100
t=16768 A0 gather critical=power(6%) energy=100
t=16838 A1 deposit critical=power(6%) energy=100
t=16896 A0 gather critical=thermal(7%) energy=100
t=16947 A1 process critical=power(6%) energy=100
t=17009 A0 gather critical=power(6%) energy=99
t=17094 A1 deposit critical=power(5%) energy=100
t=17146 A0 gather critical=thermal(6%) energy=99
t=17373 A1 gather critical=power(5%) energy=100
t=17436 A1 gather critical=power(4%) energy=99
t=17473 A1 gather critical=power(4%) energy=98
t=17553 A0 noop critical=power(4%) energy=99
t=17612 A1 gather critical=power(3%) energy=97
t=17631 A0 process critical=power(3%) energy=100
t=17727 A0 deposit critical=power(3%) energy=100
t=17760 A0 process critical=thermal(3%) energy=100
t=17801 A0 deposit critical=thermal(3%) energy=100
t=17825 A0 process critical=thermal(3%) energy=100
t=17857 A0 deposit critical=thermal(3%) energy=100
t=17914 A1 noop critical=thermal(3%) energy=97
t=17956 A0 process critical=thermal(3%) energy=100
