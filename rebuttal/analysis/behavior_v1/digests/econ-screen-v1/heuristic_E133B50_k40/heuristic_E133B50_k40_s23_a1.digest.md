## H. HEADER
t=0-12723 unit_id=econ-screen-v1/heuristic_E133B50_k40/s23_a1 controller=heuristic condition=heuristic_E133B50_k40 config=econ_m133_b50_1x arm=k40 K=40 jitter_cv=0.5 seed=23
t=0-12723 outcome=loss survival=12723/18000 realized_gap=46.58 cv=0.67 dispatches=273 log_steps=236 deposits(bin)=70
t=0-12723 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-12723 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12723 digest_version=1.1 est_tokens=4619 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=8 B=15 (OBS t=2019) I=100.0
t=3600 20% T=16 P=20 B=12 (OBS t=3501) I=100.0
t=5400 30% T=14 P=4 B=23 (OBS t=5524) I=100.0
t=7200 40% T=8 P=15 B=20 (OBS t=7025) I=64.1
t=9000 50% T=7 P=2 B=15 (OBS t=9052) I=64.1
t=10800 60% T=4 P=4 B=11 (OBS t=11026) I=64.1
t=12600 70% T=0 P=2 B=7 (OBS t=12547) I=12.3
t=1516 power first <= 25% (controller critical= readout)
t=3192 biofilter first <= 25% (controller critical= readout)
t=4264 thermal first <= 25% (controller critical= readout)
t=5341 power first <= 10% (controller critical= readout)
t=5976 power first <= 0% (controller critical= readout)
t=7655 thermal first <= 10% (controller critical= readout)
t=12642 thermal first <= 0% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=12723 integrity floor 0.00
t=12723 DEATH killing lane (last critical readout): thermal (0% at t=12670)

## T. TRIP/CYCLE TABLE
t=21-1145 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 399t in 5 spans
t=1145-2597 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 536t in 5 spans
t=2597-4089 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 448t in 5 spans
t=4089-5544 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 651t in 5 spans
t=5544-6865 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 508t in 5 spans
t=6865-8356 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 561t in 5 spans
t=8356-9708 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 612t in 5 spans
t=9708-10578 A0.C8 Z0>Z2 120t | gather x2 Z2(T)x2 | >Z0 119t | process x2 | deposit x2 | idle 266t in 3 spans
t=10578-11945 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 432t in 5 spans
t=11945-12724 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-12723 A0 SUMMARY cycles=10 gathers/trip={2: 1, 4: 9} zone_lanes={'T': 18, 'P': 16, 'B/T': 4} mean_cycle=1270t idle=4413t (34.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 38, 'noop': 9, 'process': 34, 'deposit': 34}
t=104-1269 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 342t in 5 spans
t=1269-2661 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 541t in 5 spans
t=2661-4174 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 414t in 5 spans
t=4174-5660 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 631t in 5 spans
t=5660-7191 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 670t in 5 spans
t=7191-8479 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 454t in 5 spans
t=8479-9735 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 510t in 5 spans
t=9735-10952 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 467t in 5 spans
t=10952-12500 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 516t in 5 spans
t=12500-12724 A1.C10 Z0>Z2 120t | gather x2 Z2(T)x2
t=0-12723 A1 SUMMARY cycles=10 gathers/trip={2: 1, 4: 9} zone_lanes={'T': 18, 'P': 16, 'B/T': 4} mean_cycle=1262t idle=4629t (36.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 38, 'noop': 9, 'process': 36, 'deposit': 36}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5976-6334 E.2 integrity 100.0->64.1 (declining)
t=5976 E.3 power at 0% (offline) per controller critical= readout | agents: A0 route>Z0 move, A1 Z3 noop
t=11457-11974 E.4 integrity 64.1->12.3 (declining)
t=12601-12723 E.5 integrity 12.3->0.0 (declining)
t=12642 E.6 thermal at 0% (offline) per controller critical= readout | agents: A0 route>Z0 move, A1 Z2 move
t=12724 E.7 end of metrics log outcome=loss
t=11824-12723 TERMINAL SEGMENT (last 15 logged steps):
t=11824 A1 process critical=power(0%) energy=100
t=11910 A0 deposit critical=power(0%) energy=100
t=11974 A1 deposit critical=power(0%) energy=100
t=12007 A1 process critical=power(5%) energy=100
t=12065 A1 deposit critical=power(5%) energy=100
t=12097 A1 process critical=thermal(5%) energy=100
t=12183 A0 gather critical=thermal(4%) energy=100
t=12198 A1 deposit critical=thermal(4%) energy=100
t=12267 A0 gather critical=thermal(3%) energy=100
t=12331 A1 process critical=thermal(3%) energy=100
t=12378 A0 gather critical=thermal(2%) energy=99
t=12422 A1 deposit critical=thermal(2%) energy=100
t=12471 A0 gather critical=thermal(1%) energy=99
t=12642 A1 gather critical=thermal(0%) energy=99
t=12670 A1 gather critical=thermal(0%) energy=98

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=28 {'noop': 3, 'process': 9, 'deposit': 8, 'gather': 8} bin_action_starts=21 | per-agent A0:15 A1:13
t=3600-5400 log_steps=40 {'noop': 3, 'deposit': 15, 'process': 14, 'gather': 8} bin_action_starts=26 | per-agent A0:20 A1:20
t=5400-7200 log_steps=30 {'process': 9, 'deposit': 9, 'gather': 10, 'noop': 2} bin_action_starts=25 | per-agent A0:15 A1:15
t=7200-9000 log_steps=33 {'gather': 14, 'noop': 3, 'process': 8, 'deposit': 8} bin_action_starts=28 | per-agent A0:16 A1:17
t=9000-10800 log_steps=37 {'process': 14, 'noop': 3, 'deposit': 13, 'gather': 7} bin_action_starts=26 | per-agent A0:16 A1:21
t=10800-12600 log_steps=30 {'gather': 11, 'deposit': 9, 'noop': 2, 'process': 8} bin_action_starts=25 | per-agent A0:16 A1:14
t=12600-14400 log_steps=2 {'gather': 2} bin_action_starts=2 | per-agent A1:2
t=0-12723 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:1 6000:1 8000:1 9000:1 10000:1 12000:1
t=0-12723 gathers in a zone not serving the critical lane at dispatch: 5/76

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=84 A1 move_to critical=thermal(39%) energy=100
t=184 A0 gather critical=thermal(38%) energy=100
t=206 A0 gather critical=thermal(38%) energy=99
t=235 A0 gather critical=thermal(38%) energy=98
t=265 A1 gather critical=thermal(37%) energy=100
t=303 A0 gather critical=thermal(37%) energy=97
t=351 A1 gather critical=thermal(36%) energy=99
t=455 A1 gather critical=thermal(35%) energy=98
t=517 A1 gather critical=thermal(35%) energy=97
t=606 A0 noop critical=thermal(34%) energy=90
t=641 A0 process critical=thermal(34%) energy=95
t=706 A0 deposit critical=thermal(33%) energy=100
t=742 A0 process critical=thermal(37%) energy=100
t=787 A1 noop critical=thermal(36%) energy=94
t=833 A0 deposit critical=thermal(36%) energy=100
t=847 A1 process critical=biofilter(36%) energy=100
t=872 A0 process critical=power(36%) energy=100
t=889 A1 deposit critical=power(35%) energy=100
t=948 A1 process critical=power(34%) energy=100
t=985 A0 deposit critical=power(34%) energy=100
t=1026 A1 deposit critical=power(33%) energy=100
t=1047 A0 process critical=power(33%) energy=100
t=1061 A1 process critical=power(33%) energy=100
t=1088 A0 deposit critical=power(32%) energy=100
t=1173 A1 deposit critical=power(31%) energy=100
t=1182 A1 process critical=power(31%) energy=100
t=1227 A1 deposit critical=power(30%) energy=100
t=1339 A0 gather critical=power(28%) energy=100
t=1387 A0 gather critical=power(27%) energy=100
t=1443 A1 gather critical=power(26%) energy=100
t=1488 A0 gather critical=power(26%) energy=99
t=1516 A1 gather critical=power(25%) energy=100
t=1563 A0 gather critical=power(24%) energy=99
t=1609 A1 gather critical=power(24%) energy=99
t=1709 A1 gather critical=power(22%) energy=99
t=1921 A0 noop critical=power(18%) energy=95
t=1965 A0 process critical=power(18%) energy=100
t=1980 A1 noop critical=power(18%) energy=92
t=2019 A1 process critical=power(17%) energy=98
t=2069 A0 deposit critical=power(16%) energy=100
t=2116 A1 deposit critical=power(21%) energy=100
t=2125 A0 process critical=power(27%) energy=100
t=2172 A1 process critical=power(26%) energy=100
t=2199 A0 deposit critical=power(26%) energy=100
t=2200 A0 process critical=biofilter(30%) energy=100
t=2227 A1 deposit critical=biofilter(30%) energy=100
t=2228 A1 process critical=biofilter(30%) energy=100
t=2241 A0 deposit critical=biofilter(30%) energy=100
t=2308 A0 process critical=biofilter(29%) energy=100
t=2395 A1 deposit critical=biofilter(29%) energy=100
t=2454 A0 deposit critical=biofilter(29%) energy=100
t=2501 A1 process critical=biofilter(28%) energy=100
t=2622 A1 deposit critical=biofilter(28%) energy=100
t=2848 A0 gather critical=biofilter(27%) energy=100
t=2885 A0 gather critical=biofilter(27%) energy=99
t=2928 A1 gather critical=biofilter(27%) energy=100
t=2975 A0 gather critical=biofilter(26%) energy=99
t=3002 A1 gather critical=biofilter(26%) energy=99
t=3045 A0 gather critical=biofilter(26%) energy=98
t=3130 A1 gather critical=biofilter(26%) energy=99
t=3192 A1 gather critical=biofilter(25%) energy=98
t=3501 A0 noop critical=biofilter(24%) energy=91
t=3528 A0 process critical=biofilter(24%) energy=95
t=3620 A1 noop critical=biofilter(23%) energy=95
t=3677 A0 deposit critical=biofilter(23%) energy=100
t=3678 A1 process critical=biofilter(27%) energy=100
t=3710 A0 process critical=biofilter(27%) energy=100
t=3731 A1 deposit critical=biofilter(27%) energy=100
t=3758 A1 process critical=thermal(30%) energy=100
t=3763 A0 deposit critical=thermal(30%) energy=100
t=3794 A0 process critical=thermal(30%) energy=100
t=3823 A1 deposit critical=thermal(30%) energy=100
t=3857 A1 process critical=thermal(29%) energy=100
t=3917 A0 deposit critical=thermal(29%) energy=100
t=3960 A1 deposit critical=thermal(28%) energy=100
t=3975 A0 process critical=thermal(28%) energy=100
t=3979 A1 process critical=thermal(28%) energy=100
t=4007 A0 deposit critical=thermal(28%) energy=100
t=4127 A1 deposit critical=thermal(27%) energy=100
t=4264 A0 gather critical=thermal(25%) energy=100
t=4291 A0 gather critical=thermal(25%) energy=99
t=4339 A1 gather critical=thermal(25%) energy=100
t=4377 A0 gather critical=thermal(24%) energy=98
t=4394 A1 gather critical=thermal(24%) energy=99
t=4425 A0 gather critical=thermal(24%) energy=97
t=4467 A1 gather critical=thermal(23%) energy=98
t=4552 A1 gather critical=thermal(22%) energy=97
t=4753 A0 noop critical=power(20%) energy=94
t=4818 A0 process critical=power(19%) energy=100
t=4889 A1 noop critical=power(18%) energy=100
t=4938 A0 deposit critical=power(17%) energy=100
t=5007 A1 process critical=power(16%) energy=100
t=5057 A0 process critical=power(15%) energy=100
t=5116 A1 deposit critical=power(14%) energy=100
t=5149 A0 deposit critical=power(14%) energy=100
t=5193 A1 process critical=power(13%) energy=100
t=5226 A0 process critical=power(12%) energy=100
t=5244 A1 deposit critical=power(12%) energy=100
t=5275 A1 process critical=power(11%) energy=100
t=5292 A0 deposit critical=power(11%) energy=100
t=5309 A0 process critical=power(11%) energy=100
t=5341 A1 deposit critical=power(10%) energy=100
t=5368 A0 deposit critical=power(10%) energy=100
t=5449 A1 process critical=power(9%) energy=100
t=5585 A1 deposit critical=power(6%) energy=100
t=5718 A0 gather critical=power(4%) energy=100
t=5745 A0 gather critical=power(4%) energy=100
t=5775 A0 gather critical=power(3%) energy=99
t=5807 A0 gather critical=power(3%) energy=99
t=5864 A1 gather critical=power(2%) energy=100
t=5976 A1 gather critical=power(0%) energy=100
t=6005 A1 gather critical=power(0%) energy=99
t=6062 A1 gather critical=power(0%) energy=99
t=6128 A0 noop critical=power(0%) energy=92
t=6187 A0 process critical=power(0%) energy=100
t=6334 A0 deposit critical=power(0%) energy=100
t=6381 A1 noop critical=power(5%) energy=92
t=6418 A0 process critical=power(5%) energy=100
t=6497 A1 process critical=power(3%) energy=100
t=6527 A0 deposit critical=power(3%) energy=100
t=6567 A1 deposit critical=power(8%) energy=100
t=6597 A0 process critical=power(14%) energy=100
t=6639 A1 process critical=power(13%) energy=100
t=6659 A0 deposit critical=power(13%) energy=100
t=6690 A0 process critical=power(18%) energy=100
t=6740 A1 deposit critical=power(17%) energy=100
t=6768 A0 deposit critical=thermal(18%) energy=100
t=6817 A1 process critical=thermal(18%) energy=100
t=6913 A1 deposit critical=thermal(17%) energy=100
t=6950 A1 process critical=thermal(17%) energy=100
t=7025 A0 gather critical=thermal(16%) energy=100
t=7075 A1 deposit critical=thermal(15%) energy=100
t=7112 A0 gather critical=thermal(15%) energy=99
t=7234 A0 gather critical=thermal(14%) energy=98
t=7304 A0 gather critical=thermal(13%) energy=97
t=7372 A1 gather critical=thermal(12%) energy=100
t=7446 A1 gather critical=thermal(12%) energy=99
t=7504 A1 gather critical=thermal(11%) energy=98
t=7542 A1 gather critical=thermal(11%) energy=97
t=7655 A0 noop critical=thermal(9%) energy=95
t=7680 A0 process critical=thermal(9%) energy=98
t=7746 A0 deposit critical=thermal(9%) energy=100
t=7834 A0 process critical=thermal(12%) energy=100
t=7885 A1 noop critical=thermal(11%) energy=100
t=7918 A0 deposit critical=thermal(11%) energy=100
t=7985 A1 process critical=thermal(12%) energy=100
t=8028 A0 process critical=thermal(12%) energy=100
t=8089 A1 deposit critical=thermal(11%) energy=100
t=8154 A0 deposit critical=thermal(12%) energy=100
t=8163 A1 process critical=thermal(14%) energy=100
t=8209 A0 process critical=thermal(14%) energy=100
t=8218 A1 deposit critical=thermal(14%) energy=100
t=8243 A1 process critical=thermal(16%) energy=100
t=8295 A0 deposit critical=thermal(15%) energy=100
t=8311 A1 deposit critical=power(16%) energy=100
t=8366 A1 process critical=power(15%) energy=100
t=8412 A1 deposit critical=power(14%) energy=100
t=8536 A0 gather critical=power(12%) energy=100
t=8560 A0 gather critical=power(11%) energy=100
t=8608 A0 gather critical=power(11%) energy=99
t=8630 A0 gather critical=power(10%) energy=99
t=8653 A1 gather critical=power(10%) energy=100
t=8730 A1 gather critical=power(9%) energy=100
t=8751 A1 gather critical=power(8%) energy=99
t=8813 A1 gather critical=power(7%) energy=99
t=8956 A0 noop critical=power(5%) energy=94
t=9052 A0 process critical=power(3%) energy=100
t=9085 A1 noop critical=power(3%) energy=91
t=9138 A0 deposit critical=power(2%) energy=100
t=9192 A1 process critical=power(7%) energy=100
t=9238 A0 process critical=power(6%) energy=100
t=9241 A1 deposit critical=power(6%) energy=100
t=9300 A1 process critical=thermal(11%) energy=100
t=9345 A0 deposit critical=thermal(11%) energy=100
t=9380 A1 deposit critical=thermal(10%) energy=100
t=9387 A0 process critical=thermal(10%) energy=100
t=9414 A1 process critical=thermal(10%) energy=100
t=9451 A0 deposit critical=thermal(9%) energy=100
t=9485 A1 deposit critical=thermal(9%) energy=100
t=9529 A0 process critical=thermal(9%) energy=100
t=9561 A1 process critical=thermal(8%) energy=100
t=9620 A0 deposit critical=thermal(8%) energy=100
t=9672 A1 deposit critical=thermal(7%) energy=100
t=9858 A0 gather critical=thermal(5%) energy=100
t=9886 A1 gather critical=thermal(5%) energy=100
t=9930 A0 gather critical=thermal(5%) energy=99
t=9981 A1 gather critical=thermal(4%) energy=99
t=10061 A1 gather critical=thermal(3%) energy=98
t=10096 A1 gather critical=thermal(3%) energy=97
t=10232 A0 noop critical=thermal(2%) energy=98
t=10269 A0 process critical=thermal(1%) energy=100
t=10302 A0 deposit critical=thermal(1%) energy=100
t=10345 A1 noop critical=thermal(5%) energy=95
t=10396 A0 process critical=thermal(4%) energy=100
t=10419 A1 process critical=thermal(4%) energy=100
t=10454 A0 deposit critical=thermal(3%) energy=100
t=10499 A1 deposit critical=thermal(5%) energy=100
t=10602 A1 process critical=thermal(6%) energy=100
t=10674 A1 deposit critical=thermal(5%) energy=100
t=10709 A1 process critical=thermal(7%) energy=100
t=10741 A0 gather critical=thermal(7%) energy=100
t=10752 A1 deposit critical=thermal(6%) energy=100
t=10790 A1 process critical=thermal(8%) energy=100
t=10842 A0 gather critical=thermal(8%) energy=99
t=10876 A1 deposit critical=thermal(7%) energy=100
t=10912 A0 gather critical=thermal(9%) energy=98
t=10959 A0 gather critical=power(8%) energy=97
t=11136 A1 gather critical=power(5%) energy=100
t=11193 A0 noop critical=power(4%) energy=92
t=11256 A1 gather critical=power(3%) energy=100
t=11286 A0 process critical=power(3%) energy=100
t=11352 A1 gather critical=power(2%) energy=99
t=11392 A0 deposit critical=power(1%) energy=100
t=11405 A1 gather critical=power(1%) energy=99
t=11432 A0 process critical=power(0%) energy=100
t=11477 A0 deposit critical=power(0%) energy=100
t=11562 A0 process critical=power(0%) energy=100
t=11712 A0 deposit critical=power(0%) energy=100
t=11756 A1 noop critical=power(0%) energy=99
t=11780 A0 process critical=power(0%) energy=100
t=11824 A1 process critical=power(0%) energy=100
t=11910 A0 deposit critical=power(0%) energy=100
t=11974 A1 deposit critical=power(0%) energy=100
t=12007 A1 process critical=power(5%) energy=100
t=12065 A1 deposit critical=power(5%) energy=100
t=12097 A1 process critical=thermal(5%) energy=100
t=12183 A0 gather critical=thermal(4%) energy=100
t=12198 A1 deposit critical=thermal(4%) energy=100
t=12267 A0 gather critical=thermal(3%) energy=100
t=12331 A1 process critical=thermal(3%) energy=100
t=12378 A0 gather critical=thermal(2%) energy=99
t=12422 A1 deposit critical=thermal(2%) energy=100
t=12471 A0 gather critical=thermal(1%) energy=99
t=12642 A1 gather critical=thermal(0%) energy=99
t=12670 A1 gather critical=thermal(0%) energy=98
