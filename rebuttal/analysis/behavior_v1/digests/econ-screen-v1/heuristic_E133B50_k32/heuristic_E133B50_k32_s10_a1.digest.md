## H. HEADER
t=0-14635 unit_id=econ-screen-v1/heuristic_E133B50_k32/s10_a1 controller=heuristic condition=heuristic_E133B50_k32 config=econ_m133_b50_1x arm=k32 K=32 jitter_cv=0.5 seed=10
t=0-14635 outcome=loss survival=14635/18000 realized_gap=39.71 cv=0.94 dispatches=369 log_steps=320 deposits(bin)=96
t=0-14635 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-14635 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-14635 digest_version=1.1 est_tokens=5866 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=9 B=15 (OBS t=2001) I=100.0
t=3600 20% T=16 P=20 B=12 (OBS t=3510) I=100.0
t=5400 30% T=15 P=4 B=23 (OBS t=5524) I=100.0
t=7200 40% T=13 P=16 B=20 (OBS t=7012) I=100.0
t=9000 50% T=11 P=15 B=15 (OBS t=9017) I=100.0
t=10800 60% T=13 P=1 B=11 (OBS t=11006) I=100.0
t=12600 70% T=5 P=2 B=7 (OBS t=12537) I=70.5
t=14400 80% T=5 P=0 B=3 (OBS t=14506) I=23.5
t=1513 power first <= 25% (controller critical= readout)
t=3378 biofilter first <= 25% (controller critical= readout)
t=4447 thermal first <= 25% (controller critical= readout)
t=5372 power first <= 10% (controller critical= readout)
t=11218 power first <= 0% (controller critical= readout)
t=12884 thermal first <= 10% (controller critical= readout)
t=13590 thermal first <= 0% (controller critical= readout)
t=11098 integrity first < 100 (99.90)
t=14635 integrity floor 0.00
t=14635 DEATH killing lane (last critical readout): power (0% at t=14616)

## T. TRIP/CYCLE TABLE
t=21-1258 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 458t in 5 spans
t=1258-2527 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 519t in 5 spans
t=2527-3807 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 270t in 4 spans
t=3807-4920 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 333t in 5 spans
t=4920-6097 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 370t in 4 spans
t=6097-7127 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 248t in 4 spans
t=7127-8180 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 405t in 5 spans
t=8180-9314 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 362t in 4 spans
t=9314-10526 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 461t in 4 spans
t=10526-11903 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 457t in 5 spans
t=11903-13035 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 297t in 3 spans
t=13035-14049 A0.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 318t in 4 spans
t=14049-14638 A0.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-14635 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 24, 'P': 24, 'B/T': 4} mean_cycle=1124t idle=4498t (30.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 52, 'noop': 12, 'process': 48, 'deposit': 48}
t=38-1337 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 485t in 5 spans
t=1337-2545 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 416t in 5 spans
t=2545-3864 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 296t in 5 spans
t=3864-4983 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 357t in 5 spans
t=4983-6210 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 425t in 5 spans
t=6210-7267 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 321t in 5 spans
t=7267-8422 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 348t in 5 spans
t=8422-9420 A1.C8 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 319t in 4 spans
t=9420-10544 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 402t in 4 spans
t=10544-11910 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 437t in 5 spans
t=11910-13172 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 330t in 5 spans
t=13172-14429 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 362t in 5 spans
t=14429-14638 A1.C13 Z0>Z3 150t | gather x1 Z3(P)
t=0-14635 A1 SUMMARY cycles=13 gathers/trip={1: 1, 4: 12} zone_lanes={'T': 24, 'P': 21, 'B/T': 4} mean_cycle=1123t idle=4498t (30.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 49, 'noop': 13, 'process': 48, 'deposit': 48}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=11098-11392 E.2 integrity 100.0->70.5 (declining)
t=11218 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=13590 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 route>Z0 move
t=13601-13622 E.5 integrity 70.5->68.3 (declining)
t=13953-14635 E.6 integrity 68.3->0.0 (declining)
t=14638 E.7 end of metrics log outcome=loss
t=13818-14635 TERMINAL SEGMENT (last 15 logged steps):
t=13818 A0 deposit critical=power(2%) energy=100
t=13823 A1 deposit critical=power(2%) energy=100
t=13835 A0 process critical=power(2%) energy=100
t=13882 A1 process critical=power(1%) energy=100
t=13928 A0 deposit critical=power(0%) energy=100
t=13997 A1 deposit critical=power(0%) energy=100
t=14070 A1 process critical=power(0%) energy=100
t=14201 A1 deposit critical=power(0%) energy=100
t=14219 A1 process critical=power(0%) energy=100
t=14297 A0 gather critical=power(0%) energy=100
t=14317 A0 gather critical=power(0%) energy=100
t=14349 A1 deposit critical=power(0%) energy=100
t=14394 A0 gather critical=power(0%) energy=99
t=14457 A0 gather critical=power(0%) energy=99
t=14616 A1 gather critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=34 {'noop': 4, 'process': 12, 'deposit': 10, 'gather': 8} bin_action_starts=24 | per-agent A0:17 A1:17
t=3600-5400 log_steps=44 {'deposit': 14, 'process': 12, 'gather': 16, 'noop': 2} bin_action_starts=35 | per-agent A0:22 A1:22
t=5400-7200 log_steps=43 {'noop': 4, 'process': 16, 'deposit': 15, 'gather': 8} bin_action_starts=30 | per-agent A0:22 A1:21
t=7200-9000 log_steps=43 {'deposit': 11, 'gather': 16, 'noop': 4, 'process': 12} bin_action_starts=35 | per-agent A0:23 A1:20
t=9000-10800 log_steps=40 {'deposit': 14, 'process': 12, 'gather': 12, 'noop': 2} bin_action_starts=30 | per-agent A0:18 A1:22
t=10800-12600 log_steps=33 {'gather': 12, 'noop': 4, 'process': 9, 'deposit': 8} bin_action_starts=27 | per-agent A0:17 A1:16
t=12600-14400 log_steps=45 {'deposit': 16, 'noop': 3, 'process': 15, 'gather': 11} bin_action_starts=31 | per-agent A0:23 A1:22
t=14400-16200 log_steps=2 {'gather': 2} bin_action_starts=4 | per-agent A0:1 A1:1
t=0-14635 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 4000:1 5000:1 7000:1 8000:1 9000:1 12000:1 13000:1
t=0-14635 gathers in a zone not serving the critical lane at dispatch: 9/101

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=18 A1 move_to critical=thermal(40%) energy=100
t=168 A0 gather critical=thermal(38%) energy=100
t=192 A1 gather critical=thermal(38%) energy=100
t=210 A0 gather critical=thermal(38%) energy=99
t=240 A1 gather critical=thermal(38%) energy=99
t=272 A0 gather critical=thermal(37%) energy=98
t=344 A1 gather critical=thermal(37%) energy=98
t=381 A0 gather critical=thermal(36%) energy=97
t=413 A1 gather critical=thermal(36%) energy=97
t=660 A0 noop critical=thermal(33%) energy=91
t=712 A1 noop critical=thermal(33%) energy=97
t=786 A0 process critical=thermal(32%) energy=100
t=813 A1 process critical=thermal(32%) energy=100
t=841 A0 deposit critical=thermal(32%) energy=100
t=870 A0 process critical=thermal(35%) energy=100
t=911 A1 deposit critical=thermal(35%) energy=100
t=943 A0 deposit critical=power(35%) energy=100
t=988 A1 process critical=power(34%) energy=100
t=1015 A0 process critical=power(33%) energy=100
t=1024 A1 deposit critical=power(33%) energy=100
t=1081 A1 process critical=power(32%) energy=100
t=1105 A0 deposit critical=power(32%) energy=100
t=1156 A0 process critical=power(31%) energy=100
t=1183 A1 deposit critical=power(31%) energy=100
t=1217 A1 process critical=power(30%) energy=100
t=1222 A0 deposit critical=power(30%) energy=100
t=1276 A1 deposit critical=power(29%) energy=100
t=1435 A0 gather critical=power(26%) energy=100
t=1488 A0 gather critical=power(26%) energy=100
t=1513 A1 gather critical=power(25%) energy=100
t=1531 A0 gather critical=power(25%) energy=99
t=1557 A1 gather critical=power(24%) energy=100
t=1583 A0 gather critical=power(24%) energy=99
t=1610 A1 gather critical=power(24%) energy=99
t=1668 A1 gather critical=power(23%) energy=99
t=1868 A0 noop critical=power(19%) energy=90
t=1906 A0 process critical=power(19%) energy=96
t=1989 A1 noop critical=power(17%) energy=97
t=2025 A0 deposit critical=power(17%) energy=100
t=2064 A1 process critical=power(22%) energy=100
t=2087 A0 process critical=power(22%) energy=100
t=2122 A1 deposit critical=power(21%) energy=100
t=2136 A0 deposit critical=power(27%) energy=100
t=2144 A1 process critical=biofilter(30%) energy=100
t=2179 A0 process critical=biofilter(30%) energy=100
t=2193 A1 deposit critical=biofilter(30%) energy=100
t=2215 A1 process critical=biofilter(30%) energy=100
t=2261 A0 deposit critical=biofilter(30%) energy=100
t=2318 A1 deposit critical=biofilter(29%) energy=100
t=2351 A0 process critical=biofilter(29%) energy=100
t=2376 A1 process critical=biofilter(29%) energy=100
t=2420 A0 deposit critical=biofilter(29%) energy=100
t=2467 A1 deposit critical=biofilter(29%) energy=100
t=2794 A0 gather critical=biofilter(27%) energy=100
t=2823 A1 gather critical=biofilter(27%) energy=100
t=2837 A0 gather critical=biofilter(27%) energy=99
t=2870 A1 gather critical=biofilter(27%) energy=99
t=2888 A0 gather critical=biofilter(27%) energy=99
t=2930 A1 gather critical=biofilter(27%) energy=99
t=2945 A0 gather critical=biofilter(26%) energy=98
t=2967 A1 gather critical=biofilter(26%) energy=98
t=3378 A0 noop critical=biofilter(24%) energy=96
t=3428 A1 noop critical=biofilter(24%) energy=99
t=3459 A0 process critical=biofilter(24%) energy=100
t=3474 A1 process critical=biofilter(24%) energy=100
t=3510 A0 deposit critical=biofilter(24%) energy=100
t=3525 A1 deposit critical=biofilter(28%) energy=100
t=3557 A0 process critical=biofilter(32%) energy=100
t=3584 A1 process critical=biofilter(32%) energy=100
t=3612 A0 deposit critical=biofilter(31%) energy=100
t=3628 A0 process critical=thermal(32%) energy=100
t=3639 A1 deposit critical=thermal(32%) energy=100
t=3643 A1 process critical=thermal(32%) energy=100
t=3682 A0 deposit critical=thermal(31%) energy=100
t=3724 A1 deposit critical=thermal(31%) energy=100
t=3738 A0 process critical=thermal(31%) energy=100
t=3753 A1 process critical=thermal(30%) energy=100
t=3772 A0 deposit critical=thermal(30%) energy=100
t=3828 A1 deposit critical=thermal(30%) energy=100
t=3965 A0 gather critical=thermal(28%) energy=100
t=4032 A1 gather critical=thermal(28%) energy=100
t=4074 A0 gather critical=thermal(27%) energy=99
t=4110 A1 gather critical=thermal(27%) energy=99
t=4111 A0 gather critical=thermal(27%) energy=98
t=4156 A1 gather critical=thermal(26%) energy=98
t=4186 A0 gather critical=thermal(26%) energy=97
t=4214 A1 gather critical=thermal(26%) energy=97
t=4447 A0 noop critical=thermal(24%) energy=92
t=4486 A1 noop critical=thermal(23%) energy=98
t=4551 A0 process critical=thermal(22%) energy=100
t=4583 A1 process critical=thermal(22%) energy=100
t=4589 A0 deposit critical=thermal(22%) energy=100
t=4627 A0 process critical=power(22%) energy=100
t=4652 A1 deposit critical=power(22%) energy=100
t=4666 A1 process critical=power(21%) energy=100
t=4677 A0 deposit critical=power(21%) energy=100
t=4720 A0 process critical=power(21%) energy=100
t=4740 A1 deposit critical=power(20%) energy=100
t=4768 A1 process critical=power(20%) energy=100
t=4785 A0 deposit critical=power(20%) energy=100
t=4834 A0 process critical=power(19%) energy=100
t=4858 A1 deposit critical=power(18%) energy=100
t=4882 A1 process critical=power(18%) energy=100
t=4889 A0 deposit critical=power(18%) energy=100
t=4948 A1 deposit critical=power(17%) energy=100
t=5121 A0 gather critical=power(14%) energy=100
t=5152 A0 gather critical=power(14%) energy=100
t=5202 A1 gather critical=power(13%) energy=100
t=5235 A0 gather critical=power(12%) energy=99
t=5245 A1 gather critical=power(12%) energy=100
t=5272 A0 gather critical=power(12%) energy=99
t=5328 A1 gather critical=power(11%) energy=99
t=5372 A1 gather critical=power(10%) energy=99
t=5573 A0 noop critical=power(7%) energy=91
t=5587 A0 process critical=power(6%) energy=93
t=5622 A0 deposit critical=power(6%) energy=98
t=5645 A1 noop critical=power(11%) energy=93
t=5653 A0 process critical=power(11%) energy=100
t=5690 A1 process critical=power(11%) energy=99
t=5707 A0 deposit critical=power(10%) energy=100
t=5750 A0 process critical=power(16%) energy=100
t=5751 A1 deposit critical=power(16%) energy=100
t=5809 A1 process critical=power(21%) energy=100
t=5840 A0 deposit critical=power(20%) energy=100
t=5900 A1 deposit critical=power(25%) energy=100
t=5944 A0 process critical=thermal(27%) energy=100
t=5978 A1 process critical=thermal(26%) energy=100
t=6008 A0 deposit critical=thermal(26%) energy=100
t=6033 A1 deposit critical=thermal(26%) energy=100
t=6108 A1 process critical=thermal(25%) energy=100
t=6148 A1 deposit critical=thermal(25%) energy=100
t=6264 A0 gather critical=thermal(23%) energy=100
t=6305 A0 gather critical=thermal(23%) energy=99
t=6343 A0 gather critical=thermal(23%) energy=98
t=6401 A1 gather critical=thermal(22%) energy=100
t=6443 A0 gather critical=thermal(22%) energy=97
t=6472 A1 gather critical=thermal(21%) energy=99
t=6513 A1 gather critical=thermal(21%) energy=98
t=6577 A1 gather critical=thermal(20%) energy=97
t=6724 A0 noop critical=thermal(19%) energy=96
t=6739 A0 process critical=thermal(19%) energy=98
t=6770 A0 deposit critical=thermal(18%) energy=100
t=6806 A1 noop critical=thermal(22%) energy=91
t=6807 A0 process critical=thermal(22%) energy=100
t=6837 A1 process critical=thermal(22%) energy=96
t=6873 A0 deposit critical=thermal(21%) energy=100
t=6903 A1 deposit critical=thermal(23%) energy=100
t=6930 A0 process critical=thermal(25%) energy=100
t=6933 A1 process critical=thermal(25%) energy=100
t=6967 A0 deposit critical=thermal(24%) energy=100
t=7012 A1 deposit critical=thermal(26%) energy=100
t=7048 A0 process critical=thermal(28%) energy=100
t=7088 A1 process critical=thermal(27%) energy=100
t=7095 A0 deposit critical=thermal(27%) energy=100
t=7143 A1 deposit critical=thermal(29%) energy=100
t=7175 A1 process critical=power(28%) energy=100
t=7224 A1 deposit critical=power(28%) energy=100
t=7270 A0 gather critical=power(27%) energy=100
t=7315 A0 gather critical=power(26%) energy=99
t=7334 A0 gather critical=power(26%) energy=98
t=7359 A0 gather critical=power(25%) energy=97
t=7468 A1 gather critical=power(24%) energy=100
t=7494 A1 gather critical=power(23%) energy=100
t=7529 A1 gather critical=power(23%) energy=99
t=7576 A1 gather critical=power(22%) energy=99
t=7635 A0 noop critical=power(21%) energy=95
t=7692 A0 process critical=power(20%) energy=100
t=7733 A0 deposit critical=power(19%) energy=100
t=7771 A0 process critical=power(19%) energy=100
t=7819 A0 deposit critical=power(18%) energy=100
t=7872 A0 process critical=power(17%) energy=100
t=7934 A1 noop critical=power(16%) energy=95
t=7975 A0 deposit critical=power(15%) energy=100
t=8028 A1 process critical=power(14%) energy=100
t=8029 A0 process critical=power(14%) energy=100
t=8079 A1 deposit critical=power(14%) energy=100
t=8096 A0 deposit critical=power(19%) energy=100
t=8124 A1 process critical=power(19%) energy=100
t=8205 A1 deposit critical=power(17%) energy=100
t=8241 A1 process critical=power(23%) energy=100
t=8278 A1 deposit critical=power(22%) energy=100
t=8308 A1 process critical=power(28%) energy=100
t=8350 A1 deposit critical=power(27%) energy=100
t=8427 A0 gather critical=thermal(28%) energy=100
t=8467 A0 gather critical=thermal(27%) energy=100
t=8503 A0 gather critical=thermal(27%) energy=99
t=8533 A0 gather critical=thermal(27%) energy=99
t=8573 A1 gather critical=thermal(26%) energy=100
t=8599 A1 gather critical=thermal(26%) energy=99
t=8640 A1 gather critical=thermal(26%) energy=98
t=8681 A1 gather critical=thermal(25%) energy=97
t=8811 A0 noop critical=thermal(24%) energy=95
t=8812 A0 process critical=thermal(24%) energy=95
t=8859 A0 deposit critical=thermal(23%) energy=100
t=8920 A0 process critical=thermal(23%) energy=100
t=8937 A1 noop critical=thermal(23%) energy=92
t=8961 A1 process critical=thermal(22%) energy=96
t=8962 A0 deposit critical=thermal(22%) energy=100
t=8991 A0 process critical=thermal(22%) energy=100
t=9017 A1 deposit critical=thermal(22%) energy=100
t=9053 A1 process critical=thermal(23%) energy=100
t=9093 A0 deposit critical=thermal(23%) energy=100
t=9123 A1 deposit critical=thermal(23%) energy=100
t=9175 A0 process critical=thermal(24%) energy=100
t=9223 A1 process critical=thermal(24%) energy=100
t=9250 A0 deposit critical=thermal(24%) energy=100
t=9306 A1 deposit critical=thermal(23%) energy=100
t=9311 A1 process critical=thermal(25%) energy=100
t=9384 A1 deposit critical=thermal(24%) energy=100
t=9478 A0 gather critical=thermal(25%) energy=100
t=9523 A0 gather critical=thermal(25%) energy=99
t=9575 A1 gather critical=thermal(24%) energy=100
t=9604 A0 gather critical=thermal(24%) energy=98
t=9629 A1 gather critical=thermal(24%) energy=99
t=9649 A0 gather critical=thermal(24%) energy=97
t=9667 A1 gather critical=thermal(23%) energy=98
t=9709 A1 gather critical=power(23%) energy=97
t=9908 A0 noop critical=power(20%) energy=94
t=9925 A0 process critical=power(19%) energy=97
t=9983 A1 noop critical=power(18%) energy=97
t=10028 A0 deposit critical=power(18%) energy=100
t=10090 A1 process critical=power(17%) energy=100
t=10125 A0 process critical=power(16%) energy=100
t=10138 A1 deposit critical=power(16%) energy=100
t=10200 A1 process critical=power(15%) energy=100
t=10230 A0 deposit critical=power(14%) energy=100
t=10247 A1 deposit critical=power(14%) energy=100
t=10248 A0 process critical=power(14%) energy=100
t=10249 A1 process critical=power(14%) energy=100
t=10286 A0 deposit critical=power(13%) energy=100
t=10328 A1 deposit critical=power(13%) energy=100
t=10353 A0 process critical=power(12%) energy=100
t=10414 A1 process critical=power(11%) energy=100
t=10446 A0 deposit critical=power(11%) energy=100
t=10490 A1 deposit critical=power(10%) energy=100
t=10716 A0 gather critical=power(6%) energy=100
t=10754 A1 gather critical=power(6%) energy=100
t=10755 A0 gather critical=power(6%) energy=100
t=10798 A1 gather critical=power(5%) energy=100
t=10841 A0 gather critical=power(4%) energy=99
t=10890 A1 gather critical=power(3%) energy=99
t=10924 A0 gather critical=power(3%) energy=99
t=10944 A1 gather critical=power(3%) energy=99
t=11218 A0 noop critical=power(0%) energy=95
t=11255 A1 noop critical=power(0%) energy=94
t=11262 A0 process critical=power(0%) energy=100
t=11296 A1 process critical=power(0%) energy=100
t=11392 A0 deposit critical=power(0%) energy=100
t=11434 A1 deposit critical=power(5%) energy=100
t=11457 A0 process critical=power(9%) energy=100
t=11491 A1 process critical=power(8%) energy=100
t=11540 A0 deposit critical=power(8%) energy=100
t=11581 A1 deposit critical=power(9%) energy=100
t=11618 A0 process critical=power(10%) energy=100
t=11656 A1 process critical=power(10%) energy=100
t=11706 A0 deposit critical=power(9%) energy=100
t=11755 A1 deposit critical=power(10%) energy=100
t=11797 A0 process critical=power(11%) energy=100
t=11802 A1 process critical=power(11%) energy=100
t=11836 A0 deposit critical=power(11%) energy=100
t=11868 A1 deposit critical=power(12%) energy=100
t=12095 A0 gather critical=power(10%) energy=100
t=12111 A1 noop critical=power(10%) energy=100
t=12153 A0 gather critical=power(10%) energy=100
t=12173 A1 gather critical=power(9%) energy=100
t=12201 A0 gather critical=power(9%) energy=99
t=12226 A1 gather critical=power(8%) energy=100
t=12248 A0 gather critical=power(8%) energy=99
t=12310 A1 gather critical=power(7%) energy=99
t=12404 A1 gather critical=power(5%) energy=99
t=12582 A0 noop critical=power(2%) energy=91
t=12589 A0 process critical=power(2%) energy=92
t=12660 A0 deposit critical=power(1%) energy=100
t=12702 A1 noop critical=power(7%) energy=93
t=12749 A0 process critical=power(6%) energy=100
t=12767 A1 process critical=power(5%) energy=100
t=12811 A0 deposit critical=power(5%) energy=100
t=12841 A1 deposit critical=power(6%) energy=100
t=12884 A0 process critical=thermal(7%) energy=100
t=12893 A1 process critical=thermal(7%) energy=100
t=12922 A0 deposit critical=thermal(7%) energy=100
t=12923 A0 process critical=thermal(7%) energy=100
t=12940 A1 deposit critical=thermal(7%) energy=100
t=12963 A1 process critical=thermal(6%) energy=100
t=12992 A0 deposit critical=thermal(6%) energy=100
t=13036 A1 deposit critical=thermal(6%) energy=100
t=13076 A1 process critical=thermal(5%) energy=100
t=13114 A1 deposit critical=thermal(5%) energy=100
t=13203 A0 gather critical=thermal(4%) energy=100
t=13231 A0 gather critical=thermal(4%) energy=99
t=13294 A0 gather critical=thermal(3%) energy=98
t=13334 A1 gather critical=thermal(3%) energy=100
t=13335 A0 gather critical=thermal(3%) energy=97
t=13366 A1 gather critical=thermal(2%) energy=99
t=13459 A1 gather critical=thermal(1%) energy=98
t=13489 A1 gather critical=thermal(1%) energy=97
t=13590 A0 noop critical=thermal(0%) energy=91
t=13591 A0 process critical=thermal(0%) energy=91
t=13622 A0 deposit critical=thermal(0%) energy=93
t=13647 A0 process critical=thermal(4%) energy=96
t=13693 A0 deposit critical=thermal(3%) energy=100
t=13731 A0 process critical=power(4%) energy=100
t=13750 A1 noop critical=power(3%) energy=92
t=13786 A1 process critical=power(3%) energy=98
t=13818 A0 deposit critical=power(2%) energy=100
t=13823 A1 deposit critical=power(2%) energy=100
t=13835 A0 process critical=power(2%) energy=100
t=13882 A1 process critical=power(1%) energy=100
t=13928 A0 deposit critical=power(0%) energy=100
t=13997 A1 deposit critical=power(0%) energy=100
t=14070 A1 process critical=power(0%) energy=100
t=14201 A1 deposit critical=power(0%) energy=100
t=14219 A1 process critical=power(0%) energy=100
t=14297 A0 gather critical=power(0%) energy=100
t=14317 A0 gather critical=power(0%) energy=100
t=14349 A1 deposit critical=power(0%) energy=100
t=14394 A0 gather critical=power(0%) energy=99
t=14457 A0 gather critical=power(0%) energy=99
t=14616 A1 gather critical=power(0%) energy=100
