## H. HEADER
t=0-12382 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k48/s7_a1 controller=heuristic condition=heuristic_L1_k48 config=level1_1x arm=k48 K=48 jitter_cv=0.5 seed=7
t=0-12382 outcome=loss survival=12382/18000 realized_gap=55.94 cv=0.60 dispatches=222 log_steps=192 deposits(bin)=56
t=0-12382 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-12382 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12382 digest_version=1.1 est_tokens=3853 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=9 B=16 (OBS t=2046) I=100.0
t=3600 20% T=21 P=21 B=14 (OBS t=3516) I=100.0
t=5400 30% T=13 P=5 B=26 (OBS t=5560) I=100.0
t=7200 40% T=8 P=17 B=24 (OBS t=7009) I=100.0
t=9000 50% T=10 P=1 B=20 (OBS t=9057) I=100.0
t=10800 60% T=5 P=5 B=17 (OBS t=11053) I=73.5
t=1 thermal first <= 25% (controller critical= readout)
t=953 power first <= 25% (controller critical= readout)
t=1828 power first <= 10% (controller critical= readout)
t=3042 biofilter first <= 25% (controller critical= readout)
t=6569 thermal first <= 10% (controller critical= readout)
t=9212 power first <= 0% (controller critical= readout)
t=9131 integrity first < 100 (99.90)
t=12382 integrity floor 0.00
t=12382 DEATH killing lane (last critical readout): power (0% at t=12289)

## T. TRIP/CYCLE TABLE
t=21-1633 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 659t in 4 spans
t=1633-3209 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 649t in 5 spans
t=3209-5162 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 670t in 4 spans
t=5162-6770 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 784t in 5 spans
t=6770-8291 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 599t in 5 spans (long: t=7862-8122)
t=8291-9995 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 535t in 4 spans
t=9995-11694 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 743t in 4 spans (long: t=10842-11098)
t=11694-12382 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-12382 A0 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'T': 12, 'P': 16, 'B/T': 4} mean_cycle=1545t idle=4639t (37.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 32, 'noop': 7, 'process': 28, 'deposit': 28}
t=63-1696 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 728t in 5 spans
t=1696-3354 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 726t in 5 spans
t=3354-5353 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 745t in 5 spans
t=5353-6937 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 775t in 5 spans (long: t=6376-6626)
t=6937-8453 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 591t in 5 spans
t=8453-10064 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 567t in 5 spans
t=10064-11762 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 736t in 5 spans
t=11762-12382 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-12382 A1 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'T': 12, 'P': 16, 'B/T': 4} mean_cycle=1540t idle=4911t (39.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 32, 'noop': 7, 'process': 28, 'deposit': 28}

## E. EVENT LOG
t=0 E.1 warn: 7 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=9131-9395 E.2 integrity 100.0->73.5 (declining)
t=9212 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 route>Z0 move
t=11647-12382 E.4 integrity 73.5->0.0 (declining, until end)
t=12382 E.5 end of metrics log outcome=loss
t=11425-12382 TERMINAL SEGMENT (last 15 logged steps):
t=11425 A0 deposit critical=power(2%) energy=100
t=11426 A1 process critical=power(2%) energy=100
t=11465 A0 process critical=power(1%) energy=100
t=11469 A1 deposit critical=power(1%) energy=100
t=11537 A1 process critical=power(1%) energy=100
t=11593 A0 deposit critical=power(0%) energy=100
t=11626 A1 deposit critical=power(0%) energy=100
t=11872 A0 gather critical=power(0%) energy=100
t=11919 A0 gather critical=power(0%) energy=100
t=11992 A1 gather critical=power(0%) energy=100
t=12076 A0 gather critical=power(0%) energy=99
t=12163 A1 gather critical=power(0%) energy=100
t=12195 A0 gather critical=power(0%) energy=99
t=12264 A1 gather critical=power(0%) energy=99
t=12289 A1 gather critical=power(0%) energy=99

## C. CONTROLLER TURN USE
t=0-1800 log_steps=28 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=22 | per-agent A0:14 A1:14
t=1800-3600 log_steps=28 {'gather': 10, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=22 | per-agent A0:15 A1:13
t=3600-5400 log_steps=26 {'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:13 A1:13
t=5400-7200 log_steps=29 {'gather': 11, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=23 | per-agent A0:14 A1:15
t=7200-9000 log_steps=29 {'gather': 11, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=24 | per-agent A0:14 A1:15
t=9000-10800 log_steps=27 {'noop': 3, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=21 | per-agent A0:14 A1:13
t=10800-12600 log_steps=25 {'process': 8, 'noop': 1, 'deposit': 8, 'gather': 8} bin_action_starts=20 | per-agent A0:12 A1:13
t=0-12382 critical-lane priority flips per 1000 ticks: 0:1 3000:1 4000:1 6000:1 8000:1 9000:1 11000:1
t=0-12382 gathers in a zone not serving the critical lane at dispatch: 0/64

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=43 A1 move_to critical=thermal(20%) energy=100
t=186 A0 gather critical=thermal(19%) energy=100
t=212 A1 gather critical=thermal(19%) energy=100
t=255 A0 gather critical=thermal(19%) energy=99
t=330 A1 gather critical=thermal(19%) energy=99
t=388 A0 gather critical=thermal(19%) energy=98
t=461 A1 gather critical=thermal(18%) energy=98
t=515 A0 gather critical=thermal(18%) energy=97
t=572 A1 gather critical=thermal(18%) energy=97
t=821 A0 noop critical=thermal(17%) energy=91
t=828 A1 noop critical=thermal(17%) energy=90
t=834 A0 process critical=thermal(17%) energy=92
t=861 A1 process critical=thermal(17%) energy=95
t=898 A0 deposit critical=thermal(17%) energy=100
t=953 A1 deposit critical=power(17%) energy=100
t=1000 A0 process critical=power(17%) energy=100
t=1061 A1 process critical=power(17%) energy=100
t=1094 A0 deposit critical=power(16%) energy=100
t=1149 A1 deposit critical=power(16%) energy=100
t=1206 A0 process critical=power(15%) energy=100
t=1238 A1 process critical=power(15%) energy=100
t=1327 A0 deposit critical=power(14%) energy=100
t=1388 A1 deposit critical=power(14%) energy=100
t=1465 A0 process critical=power(13%) energy=100
t=1498 A1 process critical=power(13%) energy=100
t=1528 A0 deposit critical=power(13%) energy=100
t=1568 A1 deposit critical=power(12%) energy=100
t=1828 A0 gather critical=power(10%) energy=100
t=1905 A1 gather critical=power(10%) energy=100
t=1934 A0 gather critical=power(10%) energy=100
t=1988 A1 gather critical=power(9%) energy=100
t=2046 A0 gather critical=power(9%) energy=99
t=2058 A1 gather critical=power(9%) energy=99
t=2107 A0 gather critical=power(8%) energy=99
t=2186 A1 gather critical=power(8%) energy=99
t=2420 A0 noop critical=power(6%) energy=91
t=2488 A1 noop critical=power(5%) energy=95
t=2552 A0 process critical=power(5%) energy=100
t=2623 A1 process critical=power(4%) energy=100
t=2706 A0 deposit critical=power(3%) energy=100
t=2763 A1 deposit critical=power(6%) energy=100
t=2814 A0 process critical=power(9%) energy=100
t=2831 A1 process critical=power(8%) energy=100
t=2894 A0 deposit critical=power(8%) energy=100
t=2927 A1 deposit critical=power(11%) energy=100
t=2964 A0 process critical=power(13%) energy=100
t=2982 A1 process critical=power(13%) energy=100
t=3007 A0 deposit critical=power(13%) energy=100
t=3042 A0 process critical=biofilter(15%) energy=100
t=3121 A1 deposit critical=biofilter(15%) energy=100
t=3122 A0 deposit critical=biofilter(15%) energy=100
t=3135 A1 process critical=biofilter(15%) energy=100
t=3272 A1 deposit critical=biofilter(14%) energy=100
t=3516 A0 gather critical=biofilter(14%) energy=100
t=3590 A0 gather critical=biofilter(14%) energy=99
t=3642 A1 gather critical=biofilter(14%) energy=100
t=3696 A0 gather critical=biofilter(14%) energy=99
t=3754 A1 gather critical=biofilter(14%) energy=99
t=3840 A0 gather critical=biofilter(13%) energy=98
t=3903 A1 gather critical=biofilter(13%) energy=99
t=4024 A1 gather critical=biofilter(13%) energy=98
t=4347 A0 noop critical=biofilter(13%) energy=95
t=4352 A0 process critical=biofilter(12%) energy=96
t=4396 A0 deposit critical=biofilter(12%) energy=100
t=4468 A1 noop critical=power(13%) energy=91
t=4485 A0 process critical=power(13%) energy=100
t=4572 A1 process critical=power(12%) energy=100
t=4633 A0 deposit critical=power(12%) energy=100
t=4677 A1 deposit critical=power(12%) energy=100
t=4733 A0 process critical=power(11%) energy=100
t=4797 A1 process critical=power(11%) energy=100
t=4848 A0 deposit critical=power(10%) energy=100
t=4923 A1 deposit critical=power(10%) energy=100
t=4955 A0 process critical=power(9%) energy=100
t=4993 A1 process critical=power(9%) energy=100
t=5066 A0 deposit critical=power(8%) energy=100
t=5115 A1 deposit critical=power(8%) energy=100
t=5213 A1 process critical=power(7%) energy=100
t=5296 A1 deposit critical=power(7%) energy=100
t=5348 A0 gather critical=power(6%) energy=100
t=5393 A0 gather critical=power(6%) energy=100
t=5437 A0 gather critical=power(6%) energy=99
t=5478 A0 gather critical=power(5%) energy=99
t=5560 A1 gather critical=power(5%) energy=100
t=5661 A1 gather critical=power(4%) energy=100
t=5679 A1 gather critical=power(4%) energy=99
t=5708 A1 gather critical=power(3%) energy=99
t=5846 A0 noop critical=power(2%) energy=96
t=5915 A0 process critical=power(2%) energy=100
t=5971 A0 deposit critical=power(1%) energy=100
t=6022 A1 noop critical=power(4%) energy=94
t=6074 A0 process critical=power(3%) energy=100
t=6136 A1 process critical=power(3%) energy=100
t=6180 A0 deposit critical=power(3%) energy=100
t=6235 A1 deposit critical=power(5%) energy=100
t=6297 A0 process critical=power(8%) energy=100
t=6345 A1 process critical=power(7%) energy=100
t=6411 A0 deposit critical=power(7%) energy=100
t=6473 A1 deposit critical=power(9%) energy=100
t=6569 A0 process critical=thermal(9%) energy=100
t=6625 A1 process critical=thermal(9%) energy=100
t=6663 A0 deposit critical=thermal(9%) energy=100
t=6702 A1 deposit critical=thermal(9%) energy=100
t=6820 A1 process critical=thermal(8%) energy=100
t=6860 A1 deposit critical=thermal(8%) energy=100
t=7009 A0 gather critical=thermal(8%) energy=100
t=7031 A0 gather critical=thermal(8%) energy=99
t=7085 A1 gather critical=thermal(7%) energy=100
t=7143 A0 gather critical=thermal(7%) energy=98
t=7197 A1 gather critical=thermal(7%) energy=99
t=7235 A0 gather critical=thermal(7%) energy=97
t=7299 A1 gather critical=thermal(7%) energy=98
t=7389 A1 gather critical=thermal(6%) energy=97
t=7552 A0 noop critical=thermal(6%) energy=91
t=7587 A0 process critical=thermal(6%) energy=96
t=7633 A0 deposit critical=thermal(5%) energy=100
t=7676 A0 process critical=thermal(7%) energy=100
t=7722 A1 noop critical=thermal(7%) energy=95
t=7723 A0 deposit critical=thermal(7%) energy=100
t=7759 A1 process critical=thermal(9%) energy=100
t=7831 A0 process critical=thermal(9%) energy=100
t=7851 A1 deposit critical=thermal(9%) energy=100
t=7897 A1 process critical=thermal(9%) energy=100
t=7968 A0 deposit critical=thermal(9%) energy=100
t=8037 A1 deposit critical=power(9%) energy=100
t=8121 A0 process critical=power(8%) energy=100
t=8128 A1 process critical=power(8%) energy=100
t=8168 A0 deposit critical=power(8%) energy=100
t=8208 A1 deposit critical=power(7%) energy=100
t=8345 A1 process critical=power(6%) energy=100
t=8420 A1 deposit critical=power(6%) energy=100
t=8497 A0 gather critical=power(5%) energy=100
t=8561 A0 gather critical=power(5%) energy=100
t=8638 A1 gather critical=power(4%) energy=100
t=8682 A0 gather critical=power(4%) energy=99
t=8735 A1 gather critical=power(3%) energy=100
t=8802 A0 gather critical=power(3%) energy=99
t=8853 A1 gather critical=power(2%) energy=99
t=8984 A1 gather critical=power(1%) energy=99
t=9212 A0 noop critical=power(0%) energy=100
t=9232 A0 process critical=power(0%) energy=100
t=9302 A1 noop critical=power(0%) energy=93
t=9344 A1 process critical=power(0%) energy=99
t=9395 A0 deposit critical=power(0%) energy=100
t=9460 A1 deposit critical=power(2%) energy=100
t=9513 A0 process critical=power(5%) energy=100
t=9576 A1 process critical=power(5%) energy=100
t=9587 A0 deposit critical=power(4%) energy=100
t=9599 A0 process critical=power(7%) energy=100
t=9662 A1 deposit critical=power(7%) energy=100
t=9687 A0 deposit critical=thermal(8%) energy=100
t=9710 A1 process critical=thermal(8%) energy=100
t=9723 A0 process critical=thermal(8%) energy=100
t=9801 A1 deposit critical=thermal(7%) energy=100
t=9867 A0 deposit critical=thermal(7%) energy=100
t=9950 A1 process critical=thermal(7%) energy=100
t=10023 A1 deposit critical=thermal(6%) energy=100
t=10196 A0 gather critical=thermal(6%) energy=100
t=10223 A1 gather critical=thermal(6%) energy=100
t=10308 A0 gather critical=thermal(5%) energy=99
t=10380 A1 gather critical=thermal(5%) energy=99
t=10424 A0 gather critical=thermal(5%) energy=98
t=10425 A1 gather critical=thermal(5%) energy=98
t=10507 A0 gather critical=thermal(5%) energy=97
t=10553 A1 gather critical=thermal(4%) energy=97
t=10787 A0 noop critical=thermal(4%) energy=91
t=10811 A0 process critical=thermal(3%) energy=95
t=10886 A1 noop critical=thermal(3%) energy=97
t=10970 A0 deposit critical=thermal(3%) energy=100
t=11053 A1 process critical=thermal(5%) energy=100
t=11097 A0 process critical=thermal(4%) energy=100
t=11127 A1 deposit critical=power(4%) energy=100
t=11199 A0 deposit critical=power(4%) energy=100
t=11250 A1 process critical=power(3%) energy=100
t=11301 A0 process critical=power(3%) energy=100
t=11383 A1 deposit critical=power(2%) energy=100
t=11425 A0 deposit critical=power(2%) energy=100
t=11426 A1 process critical=power(2%) energy=100
t=11465 A0 process critical=power(1%) energy=100
t=11469 A1 deposit critical=power(1%) energy=100
t=11537 A1 process critical=power(1%) energy=100
t=11593 A0 deposit critical=power(0%) energy=100
t=11626 A1 deposit critical=power(0%) energy=100
t=11872 A0 gather critical=power(0%) energy=100
t=11919 A0 gather critical=power(0%) energy=100
t=11992 A1 gather critical=power(0%) energy=100
t=12076 A0 gather critical=power(0%) energy=99
t=12163 A1 gather critical=power(0%) energy=100
t=12195 A0 gather critical=power(0%) energy=99
t=12264 A1 gather critical=power(0%) energy=99
t=12289 A1 gather critical=power(0%) energy=99
