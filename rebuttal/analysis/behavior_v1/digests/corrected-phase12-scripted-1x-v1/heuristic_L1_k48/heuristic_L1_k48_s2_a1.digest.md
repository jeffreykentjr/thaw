## H. HEADER
t=0-14391 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k48/s2_a1 controller=heuristic condition=heuristic_L1_k48 config=level1_1x arm=k48 K=48 jitter_cv=0.5 seed=2
t=0-14391 outcome=loss survival=14391/18000 realized_gap=52.64 cv=0.53 dispatches=274 log_steps=239 deposits(bin)=71
t=0-14391 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-14391 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-14391 digest_version=1.1 est_tokens=4680 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=9 B=17 (OBS t=2000) I=100.0
t=3600 20% T=21 P=21 B=14 (OBS t=3508) I=100.0
t=5400 30% T=13 P=8 B=26 (OBS t=5544) I=100.0
t=7200 40% T=10 P=17 B=24 (OBS t=7024) I=100.0
t=9000 50% T=10 P=12 B=20 (OBS t=9039) I=100.0
t=10800 60% T=10 P=2 B=17 (OBS t=11021) I=100.0
t=12600 70% T=6 P=3 B=14 (OBS t=12518) I=49.8
t=1 thermal first <= 25% (controller critical= readout)
t=789 biofilter first <= 25% (controller critical= readout)
t=843 power first <= 25% (controller critical= readout)
t=1815 power first <= 10% (controller critical= readout)
t=6313 thermal first <= 10% (controller critical= readout)
t=11238 power first <= 0% (controller critical= readout)
t=14069 thermal first <= 0% (controller critical= readout)
t=11257 integrity first < 100 (99.90)
t=14391 integrity floor 0.00
t=14391 DEATH killing lane (last critical readout): thermal (0% at t=14373)

## T. TRIP/CYCLE TABLE
t=21-1404 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 621t in 4 spans
t=1404-2776 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 526t in 4 spans
t=2776-4302 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 606t in 5 spans
t=4302-6096 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 643t in 5 spans
t=6096-7606 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 711t in 5 spans
t=7606-9144 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 662t in 5 spans
t=9144-10790 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 780t in 5 spans
t=10790-12270 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 475t in 5 spans
t=12270-13911 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 654t in 5 spans
t=13911-14391 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-14391 A0 SUMMARY cycles=10 gathers/trip={4: 10} zone_lanes={'T': 12, 'P': 24, 'B/T': 4} mean_cycle=1437t idle=5678t (39.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 40, 'noop': 9, 'process': 36, 'deposit': 36}
t=125-1447 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 587t in 5 spans
t=1447-3001 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 598t in 5 spans
t=3001-4888 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 861t in 5 spans (long: t=4581-4869)
t=4888-6454 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 666t in 5 spans
t=6454-7980 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 703t in 5 spans
t=7980-9562 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 589t in 5 spans
t=9562-11327 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 828t in 5 spans (long: t=10487-10744,t=10915-11182)
t=11327-13010 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 643t in 4 spans (long: t=12372-12644)
t=13010-14391 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x3 | idle 337t in 4 spans
t=0-14391 A1 SUMMARY cycles=9 gathers/trip={4: 9} zone_lanes={'T': 12, 'P': 20, 'B/T': 4} mean_cycle=1585t idle=5917t (41.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 36, 'noop': 9, 'process': 36, 'deposit': 35}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=11238 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z0 noop
t=11257-11758 E.3 integrity 100.0->49.8 (declining)
t=13259-13341 E.4 integrity 49.8->41.5 (declining)
t=13717-13729 E.5 integrity 41.5->40.2 (declining)
t=13980-14062 E.6 integrity 40.2->31.9 (declining)
t=14069 E.7 thermal at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 Z0 noop
t=14134-14391 E.8 integrity 31.9->0.0 (declining, until end)
t=14391 E.9 end of metrics log outcome=loss
t=13729-14391 TERMINAL SEGMENT (last 15 logged steps):
t=13729 A0 deposit critical=power(0%) energy=100
t=13754 A0 process critical=power(1%) energy=100
t=13844 A0 deposit critical=power(0%) energy=100
t=13927 A1 noop critical=power(0%) energy=92
t=13969 A1 process critical=power(0%) energy=98
t=14062 A1 deposit critical=power(0%) energy=100
t=14069 A1 process critical=thermal(0%) energy=100
t=14089 A0 gather critical=thermal(0%) energy=100
t=14149 A1 deposit critical=thermal(0%) energy=100
t=14223 A0 gather critical=thermal(0%) energy=100
t=14247 A1 process critical=thermal(0%) energy=100
t=14298 A0 gather critical=thermal(0%) energy=99
t=14332 A1 deposit critical=thermal(0%) energy=100
t=14333 A0 gather critical=thermal(0%) energy=99
t=14373 A1 process critical=thermal(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=34 {'move_to': 2, 'gather': 14, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=28 | per-agent A0:18 A1:16
t=1800-3600 log_steps=30 {'gather': 10, 'noop': 3, 'process': 9, 'deposit': 8} bin_action_starts=25 | per-agent A0:15 A1:15
t=3600-5400 log_steps=25 {'deposit': 8, 'process': 7, 'noop': 2, 'gather': 8} bin_action_starts=19 | per-agent A0:12 A1:13
t=5400-7200 log_steps=31 {'process': 10, 'deposit': 10, 'noop': 3, 'gather': 8} bin_action_starts=22 | per-agent A0:17 A1:14
t=7200-9000 log_steps=31 {'process': 11, 'deposit': 10, 'gather': 8, 'noop': 2} bin_action_starts=23 | per-agent A0:16 A1:15
t=9000-10800 log_steps=28 {'deposit': 9, 'process': 9, 'gather': 8, 'noop': 2} bin_action_starts=22 | per-agent A0:14 A1:14
t=10800-12600 log_steps=29 {'deposit': 9, 'process': 8, 'gather': 10, 'noop': 2} bin_action_starts=22 | per-agent A0:15 A1:14
t=12600-14400 log_steps=31 {'process': 10, 'gather': 10, 'deposit': 9, 'noop': 2} bin_action_starts=24 | per-agent A0:15 A1:16
t=0-14391 critical-lane priority flips per 1000 ticks: 0:2 2000:1 4000:1 5000:1 7000:1 8000:2 9000:1 10000:1 14000:1
t=0-14391 gathers in a zone not serving the critical lane at dispatch: 4/76

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=105 A1 move_to critical=thermal(20%) energy=100
t=194 A0 gather critical=thermal(19%) energy=100
t=246 A0 gather critical=thermal(19%) energy=99
t=314 A1 gather critical=thermal(19%) energy=100
t=328 A0 gather critical=thermal(19%) energy=98
t=366 A1 gather critical=thermal(19%) energy=99
t=396 A0 gather critical=thermal(19%) energy=97
t=418 A1 gather critical=thermal(18%) energy=98
t=482 A1 gather critical=thermal(18%) energy=97
t=642 A0 noop critical=thermal(18%) energy=90
t=643 A0 process critical=thermal(18%) energy=91
t=720 A1 noop critical=thermal(17%) energy=91
t=759 A0 deposit critical=thermal(17%) energy=100
t=789 A1 process critical=biofilter(19%) energy=100
t=843 A0 process critical=power(18%) energy=100
t=897 A1 deposit critical=power(18%) energy=100
t=946 A0 deposit critical=power(17%) energy=100
t=973 A1 process critical=power(17%) energy=100
t=1026 A0 process critical=power(17%) energy=100
t=1037 A1 deposit critical=power(17%) energy=100
t=1120 A1 process critical=power(16%) energy=100
t=1138 A0 deposit critical=power(16%) energy=100
t=1181 A0 process critical=power(16%) energy=100
t=1229 A1 deposit critical=power(15%) energy=100
t=1282 A0 deposit critical=power(15%) energy=100
t=1324 A1 process critical=power(14%) energy=100
t=1385 A1 deposit critical=power(14%) energy=100
t=1584 A0 gather critical=power(12%) energy=100
t=1605 A0 gather critical=power(12%) energy=100
t=1648 A1 gather critical=power(12%) energy=100
t=1649 A0 gather critical=power(12%) energy=99
t=1700 A1 gather critical=power(11%) energy=100
t=1706 A0 gather critical=power(11%) energy=99
t=1815 A1 gather critical=power(10%) energy=99
t=1922 A1 gather critical=power(10%) energy=99
t=2107 A0 noop critical=power(8%) energy=91
t=2110 A0 process critical=power(8%) energy=91
t=2158 A0 deposit critical=power(8%) energy=98
t=2176 A0 process critical=power(11%) energy=100
t=2263 A1 noop critical=power(10%) energy=100
t=2333 A0 deposit critical=power(9%) energy=100
t=2365 A1 process critical=power(12%) energy=100
t=2366 A0 process critical=power(12%) energy=100
t=2435 A1 deposit critical=power(12%) energy=100
t=2456 A0 deposit critical=power(14%) energy=100
t=2508 A1 process critical=biofilter(16%) energy=100
t=2577 A0 process critical=biofilter(16%) energy=100
t=2620 A1 deposit critical=biofilter(15%) energy=100
t=2654 A0 deposit critical=biofilter(15%) energy=100
t=2718 A1 process critical=biofilter(15%) energy=100
t=2822 A1 deposit critical=biofilter(15%) energy=100
t=2859 A1 process critical=biofilter(15%) energy=100
t=2943 A1 deposit critical=biofilter(15%) energy=100
t=3047 A0 gather critical=biofilter(15%) energy=100
t=3076 A0 gather critical=biofilter(15%) energy=99
t=3098 A0 gather critical=biofilter(15%) energy=99
t=3140 A0 gather critical=biofilter(15%) energy=98
t=3289 A1 gather critical=biofilter(14%) energy=100
t=3330 A1 gather critical=biofilter(14%) energy=99
t=3395 A1 gather critical=biofilter(14%) energy=99
t=3469 A1 gather critical=biofilter(14%) energy=98
t=3556 A0 noop critical=biofilter(14%) energy=91
t=3596 A0 process critical=biofilter(14%) energy=97
t=3633 A0 deposit critical=biofilter(14%) energy=100
t=3665 A0 process critical=biofilter(16%) energy=100
t=3720 A0 deposit critical=biofilter(16%) energy=100
t=3816 A0 process critical=biofilter(17%) energy=100
t=3887 A1 noop critical=biofilter(17%) energy=95
t=3953 A0 deposit critical=biofilter(17%) energy=100
t=4012 A1 process critical=power(17%) energy=100
t=4046 A0 process critical=power(17%) energy=100
t=4106 A1 deposit critical=power(16%) energy=100
t=4202 A0 deposit critical=power(15%) energy=100
t=4216 A1 process critical=power(15%) energy=100
t=4352 A1 deposit critical=power(14%) energy=100
t=4405 A1 process critical=power(14%) energy=100
t=4470 A1 deposit critical=power(13%) energy=100
t=4550 A1 process critical=power(13%) energy=100
t=4650 A0 gather critical=power(12%) energy=100
t=4728 A1 deposit critical=power(11%) energy=100
t=4814 A0 gather critical=power(11%) energy=100
t=4934 A0 gather critical=power(10%) energy=99
t=4984 A0 gather critical=power(9%) energy=99
t=5072 A1 gather critical=power(8%) energy=100
t=5135 A1 gather critical=power(8%) energy=100
t=5217 A1 gather critical=power(7%) energy=99
t=5260 A1 gather critical=power(7%) energy=99
t=5313 A0 noop critical=power(7%) energy=98
t=5422 A0 process critical=power(6%) energy=100
t=5491 A0 deposit critical=power(5%) energy=100
t=5544 A0 process critical=power(8%) energy=100
t=5584 A0 deposit critical=power(7%) energy=100
t=5648 A1 noop critical=power(10%) energy=97
t=5710 A0 process critical=power(9%) energy=100
t=5784 A1 process critical=power(9%) energy=100
t=5837 A0 deposit critical=power(8%) energy=100
t=5889 A1 deposit critical=power(11%) energy=100
t=5898 A0 process critical=thermal(12%) energy=100
t=5979 A1 process critical=thermal(12%) energy=100
t=6004 A0 deposit critical=thermal(11%) energy=100
t=6095 A1 deposit critical=thermal(11%) energy=100
t=6126 A1 process critical=thermal(11%) energy=100
t=6177 A1 deposit critical=thermal(11%) energy=100
t=6214 A1 process critical=thermal(11%) energy=100
t=6244 A0 gather critical=thermal(11%) energy=100
t=6313 A1 deposit critical=thermal(10%) energy=100
t=6377 A0 gather critical=thermal(10%) energy=99
t=6473 A0 gather critical=thermal(10%) energy=98
t=6500 A0 gather critical=thermal(10%) energy=97
t=6618 A1 gather critical=thermal(9%) energy=100
t=6684 A1 gather critical=thermal(9%) energy=99
t=6727 A1 gather critical=thermal(9%) energy=98
t=6755 A0 noop critical=thermal(9%) energy=94
t=6788 A1 gather critical=thermal(9%) energy=97
t=6866 A0 process critical=thermal(8%) energy=100
t=6970 A0 deposit critical=thermal(8%) energy=100
t=7024 A0 process critical=thermal(10%) energy=100
t=7086 A0 deposit critical=thermal(9%) energy=100
t=7137 A1 noop critical=thermal(11%) energy=94
t=7213 A0 process critical=thermal(11%) energy=100
t=7280 A1 process critical=thermal(11%) energy=100
t=7281 A0 deposit critical=thermal(11%) energy=100
t=7325 A0 process critical=thermal(12%) energy=100
t=7444 A1 deposit critical=thermal(11%) energy=100
t=7461 A0 deposit critical=thermal(12%) energy=100
t=7512 A1 process critical=thermal(13%) energy=100
t=7634 A1 deposit critical=power(12%) energy=100
t=7714 A1 process critical=power(11%) energy=100
t=7749 A1 deposit critical=power(11%) energy=100
t=7792 A1 process critical=power(11%) energy=100
t=7822 A0 gather critical=power(10%) energy=100
t=7844 A1 deposit critical=power(10%) energy=100
t=7906 A0 gather critical=power(10%) energy=100
t=8008 A0 gather critical=power(9%) energy=99
t=8046 A0 gather critical=power(9%) energy=99
t=8175 A1 gather critical=power(8%) energy=100
t=8235 A1 gather critical=power(7%) energy=100
t=8292 A1 gather critical=power(7%) energy=99
t=8342 A0 noop critical=power(6%) energy=93
t=8407 A1 gather critical=power(6%) energy=99
t=8428 A0 process critical=power(6%) energy=100
t=8508 A0 deposit critical=power(5%) energy=100
t=8588 A0 process critical=power(7%) energy=100
t=8648 A0 deposit critical=power(7%) energy=100
t=8747 A0 process critical=power(9%) energy=100
t=8833 A1 noop critical=power(8%) energy=100
t=8872 A0 deposit critical=power(8%) energy=100
t=8894 A1 process critical=thermal(11%) energy=100
t=8954 A0 process critical=power(10%) energy=100
t=8995 A1 deposit critical=power(10%) energy=100
t=9039 A0 deposit critical=thermal(10%) energy=100
t=9062 A1 process critical=thermal(10%) energy=100
t=9176 A1 deposit critical=thermal(10%) energy=100
t=9234 A1 process critical=thermal(9%) energy=100
t=9289 A0 gather critical=thermal(9%) energy=100
t=9315 A1 deposit critical=thermal(9%) energy=100
t=9316 A0 gather critical=thermal(9%) energy=99
t=9357 A1 process critical=thermal(9%) energy=100
t=9390 A0 gather critical=thermal(9%) energy=98
t=9425 A1 deposit critical=thermal(9%) energy=100
t=9496 A0 gather critical=thermal(8%) energy=97
t=9743 A1 gather critical=thermal(7%) energy=100
t=9803 A1 gather critical=thermal(7%) energy=99
t=9870 A0 noop critical=thermal(7%) energy=97
t=9888 A1 gather critical=thermal(7%) energy=98
t=9962 A0 process critical=thermal(7%) energy=100
t=10013 A1 gather critical=thermal(6%) energy=97
t=10038 A0 deposit critical=thermal(6%) energy=100
t=10157 A0 process critical=thermal(8%) energy=100
t=10236 A0 deposit critical=thermal(8%) energy=100
t=10302 A0 process critical=power(8%) energy=100
t=10359 A1 noop critical=power(7%) energy=99
t=10368 A0 deposit critical=power(7%) energy=100
t=10456 A1 process critical=power(6%) energy=100
t=10540 A0 process critical=power(6%) energy=100
t=10607 A1 deposit critical=power(5%) energy=100
t=10666 A0 deposit critical=power(5%) energy=100
t=10743 A1 process critical=power(4%) energy=100
t=10835 A1 deposit critical=power(3%) energy=100
t=10884 A1 process critical=power(3%) energy=100
t=10965 A0 gather critical=power(2%) energy=100
t=11021 A1 deposit critical=power(2%) energy=100
t=11110 A0 gather critical=power(1%) energy=100
t=11181 A1 process critical=power(1%) energy=100
t=11191 A0 gather critical=power(1%) energy=99
t=11238 A1 deposit critical=power(0%) energy=100
t=11281 A0 gather critical=power(0%) energy=99
t=11537 A1 gather critical=power(0%) energy=100
t=11567 A0 noop critical=power(0%) energy=93
t=11588 A1 gather critical=power(0%) energy=100
t=11632 A0 process critical=power(0%) energy=100
t=11722 A1 gather critical=power(0%) energy=99
t=11758 A0 deposit critical=power(0%) energy=100
t=11848 A1 gather critical=power(2%) energy=99
t=11877 A0 process critical=power(2%) energy=100
t=11985 A0 deposit critical=power(1%) energy=100
t=12014 A0 process critical=power(4%) energy=100
t=12063 A0 deposit critical=power(4%) energy=100
t=12078 A0 process critical=power(4%) energy=100
t=12142 A0 deposit critical=power(4%) energy=100
t=12218 A1 noop critical=power(4%) energy=100
t=12302 A1 process critical=power(4%) energy=100
t=12340 A1 deposit critical=power(3%) energy=100
t=12341 A1 process critical=power(4%) energy=100
t=12455 A0 gather critical=power(3%) energy=100
t=12518 A1 deposit critical=power(3%) energy=100
t=12586 A0 gather critical=power(3%) energy=100
t=12643 A1 process critical=power(3%) energy=100
t=12695 A0 gather critical=power(3%) energy=99
t=12800 A1 deposit critical=power(2%) energy=100
t=12804 A0 gather critical=power(3%) energy=99
t=12844 A1 process critical=power(2%) energy=100
t=12925 A1 deposit critical=power(2%) energy=100
t=13117 A0 noop critical=power(1%) energy=92
t=13188 A0 process critical=power(1%) energy=100
t=13255 A1 gather critical=power(0%) energy=100
t=13341 A0 deposit critical=power(0%) energy=100
t=13377 A1 gather critical=power(2%) energy=100
t=13449 A0 process critical=power(1%) energy=100
t=13513 A1 gather critical=power(1%) energy=99
t=13557 A0 deposit critical=power(0%) energy=100
t=13587 A1 gather critical=power(1%) energy=99
t=13656 A0 process critical=power(0%) energy=100
t=13729 A0 deposit critical=power(0%) energy=100
t=13754 A0 process critical=power(1%) energy=100
t=13844 A0 deposit critical=power(0%) energy=100
t=13927 A1 noop critical=power(0%) energy=92
t=13969 A1 process critical=power(0%) energy=98
t=14062 A1 deposit critical=power(0%) energy=100
t=14069 A1 process critical=thermal(0%) energy=100
t=14089 A0 gather critical=thermal(0%) energy=100
t=14149 A1 deposit critical=thermal(0%) energy=100
t=14223 A0 gather critical=thermal(0%) energy=100
t=14247 A1 process critical=thermal(0%) energy=100
t=14298 A0 gather critical=thermal(0%) energy=99
t=14332 A1 deposit critical=thermal(0%) energy=100
t=14333 A0 gather critical=thermal(0%) energy=99
t=14373 A1 process critical=thermal(0%) energy=100
