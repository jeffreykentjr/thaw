## H. HEADER
t=0-13710 unit_id=econ-screen-v1/heuristic_E133B50_k28/s12_a1 controller=heuristic condition=heuristic_E133B50_k28 config=econ_m133_b50_1x arm=k28 K=28 jitter_cv=0.5 seed=12
t=0-13710 outcome=loss survival=13710/18000 realized_gap=40.69 cv=0.99 dispatches=337 log_steps=290 deposits(bin)=87
t=0-13710 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-13710 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-13710 digest_version=1.1 est_tokens=5435 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=14 B=15 (OBS t=2040) I=100.0
t=3600 20% T=16 P=20 B=16 (OBS t=3512) I=100.0
t=5400 30% T=15 P=4 B=23 (OBS t=5512) I=100.0
t=7200 40% T=13 P=15 B=20 (OBS t=7016) I=100.0
t=9000 50% T=11 P=15 B=15 (OBS t=9031) I=100.0
t=10800 60% T=9 P=5 B=11 (OBS t=11019) I=100.0
t=12600 70% T=1 P=6 B=7 (OBS t=12516) I=97.8
t=1494 power first <= 25% (controller critical= readout)
t=3261 biofilter first <= 25% (controller critical= readout)
t=4385 thermal first <= 25% (controller critical= readout)
t=5552 power first <= 10% (controller critical= readout)
t=10832 power first <= 0% (controller critical= readout)
t=12176 thermal first <= 10% (controller critical= readout)
t=12789 thermal first <= 0% (controller critical= readout)
t=12074 integrity first < 100 (99.90)
t=13710 integrity floor 0.00
t=13710 DEATH killing lane (last critical readout): power (0% at t=13630)

## T. TRIP/CYCLE TABLE
t=21-1234 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 451t in 5 spans
t=1234-2411 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 440t in 4 spans
t=2411-3806 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 405t in 5 spans
t=3806-4891 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 366t in 5 spans
t=4891-6106 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 414t in 5 spans
t=6106-7005 A0.C6 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 303t in 4 spans
t=7005-8195 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 482t in 5 spans
t=8195-8919 A0.C8 Z0>Z3 150t | gather x2 Z3(P)x2 | >Z0 149t | process x2 | deposit x2 | idle 181t in 3 spans
t=8919-10008 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 336t in 5 spans
t=10008-11276 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 436t in 5 spans
t=11276-12459 A0.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 329t in 5 spans
t=12459-13693 A0.C12 Z0>Z2 120t | gather x3 Z2(T)x3 | >Z0 119t | process x3 | deposit x3 | idle 307t in 4 spans
t=13693-13710 A0.C13 Z0>? ?t | ABORTED no gather
t=0-13710 A0 SUMMARY cycles=13 gathers/trip={0: 1, 2: 1, 3: 2, 4: 9} zone_lanes={'T': 22, 'P': 18, 'B/T': 4} mean_cycle=1053t idle=4450t (32.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 44, 'noop': 12, 'process': 44, 'deposit': 44}
t=29-1298 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 494t in 5 spans
t=1298-2487 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 462t in 5 spans
t=2487-3851 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 412t in 5 spans
t=3851-4955 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 380t in 5 spans
t=4955-6136 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 366t in 4 spans
t=6136-6738 A1.C6 Z0>Z2 120t | gather x1 Z2(T) | >Z0 119t | process x1 | deposit x1 | idle 169t in 2 spans
t=6738-7868 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 430t in 5 spans
t=7868-8950 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 300t in 5 spans
t=8950-10048 A1.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 335t in 4 spans
t=10048-11301 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 438t in 5 spans
t=11301-12474 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 328t in 5 spans
t=12474-13710 A1.C12 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x3 | deposit x2 | idle 205t in 3 spans
t=0-13710 A1 SUMMARY cycles=12 gathers/trip={1: 1, 4: 11} zone_lanes={'T': 21, 'P': 20, 'B/T': 4} mean_cycle=1140t idle=4319t (31.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 45, 'noop': 12, 'process': 44, 'deposit': 43}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=10832 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 process
t=12074-12095 E.3 integrity 100.0->97.8 (declining)
t=12789 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z2 noop, A1 Z2 noop
t=12801-13710 E.5 integrity 97.8->0.0 (declining, until end)
t=13710 E.6 end of metrics log outcome=loss
t=12789-13710 TERMINAL SEGMENT (last 15 logged steps):
t=12789 A1 gather critical=thermal(0%) energy=98
t=12844 A1 gather critical=thermal(0%) energy=97
t=13099 A0 noop critical=thermal(0%) energy=91
t=13147 A0 process critical=thermal(0%) energy=93
t=13187 A1 noop critical=thermal(0%) energy=90
t=13214 A0 deposit critical=thermal(0%) energy=94
t=13259 A1 process critical=power(0%) energy=98
t=13293 A0 process critical=power(0%) energy=100
t=13402 A1 deposit critical=power(0%) energy=100
t=13407 A1 process critical=power(0%) energy=100
t=13426 A0 deposit critical=power(0%) energy=100
t=13442 A0 process critical=power(0%) energy=100
t=13535 A1 deposit critical=power(0%) energy=100
t=13574 A0 deposit critical=power(0%) energy=100
t=13630 A1 process critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=38 {'noop': 4, 'process': 14, 'deposit': 12, 'gather': 8} bin_action_starts=26 | per-agent A0:19 A1:19
t=3600-5400 log_steps=40 {'deposit': 12, 'process': 10, 'gather': 16, 'noop': 2} bin_action_starts=34 | per-agent A0:20 A1:20
t=5400-7200 log_steps=37 {'noop': 4, 'process': 12, 'deposit': 12, 'gather': 9} bin_action_starts=28 | per-agent A0:20 A1:17
t=7200-9000 log_steps=41 {'gather': 9, 'noop': 4, 'process': 14, 'deposit': 14} bin_action_starts=30 | per-agent A0:19 A1:22
t=9000-10800 log_steps=37 {'gather': 16, 'noop': 4, 'process': 9, 'deposit': 8} bin_action_starts=31 | per-agent A0:19 A1:18
t=10800-12600 log_steps=41 {'process': 15, 'deposit': 16, 'gather': 8, 'noop': 2} bin_action_starts=29 | per-agent A0:20 A1:21
t=12600-14400 log_steps=20 {'gather': 7, 'noop': 2, 'process': 6, 'deposit': 5} bin_action_starts=16 | per-agent A0:10 A1:10
t=0-13710 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 4000:1 5000:1 7000:1 8000:1 9000:1 12000:1 13000:1
t=0-13710 gathers in a zone not serving the critical lane at dispatch: 0/89

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=9 A1 move_to critical=thermal(40%) energy=100
t=180 A0 gather critical=thermal(38%) energy=100
t=233 A1 gather critical=thermal(38%) energy=100
t=254 A0 gather critical=thermal(37%) energy=99
t=264 A1 gather critical=thermal(37%) energy=99
t=273 A0 gather critical=thermal(37%) energy=98
t=294 A1 gather critical=thermal(37%) energy=98
t=331 A0 gather critical=thermal(37%) energy=97
t=371 A1 gather critical=thermal(36%) energy=97
t=643 A0 noop critical=thermal(34%) energy=95
t=664 A1 noop critical=thermal(33%) energy=90
t=704 A0 process critical=thermal(33%) energy=100
t=733 A1 process critical=thermal(33%) energy=100
t=759 A0 deposit critical=thermal(32%) energy=100
t=816 A0 process critical=thermal(36%) energy=100
t=856 A1 deposit critical=thermal(35%) energy=100
t=878 A0 deposit critical=power(36%) energy=100
t=906 A1 process critical=power(35%) energy=100
t=968 A0 process critical=power(34%) energy=100
t=993 A1 deposit critical=power(34%) energy=100
t=1032 A1 process critical=power(33%) energy=100
t=1070 A0 deposit critical=power(32%) energy=100
t=1106 A1 deposit critical=power(32%) energy=100
t=1143 A0 process critical=power(31%) energy=100
t=1165 A1 process critical=power(31%) energy=100
t=1187 A0 deposit critical=power(31%) energy=100
t=1238 A1 deposit critical=power(30%) energy=100
t=1416 A0 gather critical=power(27%) energy=100
t=1441 A0 gather critical=power(26%) energy=100
t=1471 A1 gather critical=power(26%) energy=100
t=1494 A0 gather critical=power(25%) energy=99
t=1495 A1 gather critical=power(25%) energy=100
t=1543 A0 gather critical=power(25%) energy=99
t=1568 A1 gather critical=power(24%) energy=99
t=1626 A1 gather critical=power(23%) energy=99
t=1818 A0 noop critical=power(20%) energy=91
t=1831 A0 process critical=power(20%) energy=93
t=1885 A1 noop critical=power(19%) energy=92
t=1918 A0 deposit critical=power(19%) energy=100
t=1931 A1 process critical=power(24%) energy=99
t=1966 A0 process critical=power(24%) energy=100
t=1997 A1 deposit critical=power(23%) energy=100
t=2040 A0 deposit critical=power(29%) energy=100
t=2050 A1 process critical=biofilter(31%) energy=100
t=2094 A0 process critical=biofilter(30%) energy=100
t=2136 A1 deposit critical=biofilter(30%) energy=100
t=2175 A0 deposit critical=biofilter(30%) energy=100
t=2212 A1 process critical=biofilter(30%) energy=100
t=2259 A0 process critical=biofilter(30%) energy=100
t=2298 A1 deposit critical=biofilter(29%) energy=100
t=2329 A0 deposit critical=biofilter(29%) energy=100
t=2346 A1 process critical=biofilter(29%) energy=100
t=2434 A1 deposit critical=biofilter(29%) energy=100
t=2704 A0 gather critical=biofilter(28%) energy=100
t=2726 A0 gather critical=biofilter(27%) energy=99
t=2761 A1 gather critical=biofilter(27%) energy=100
t=2789 A0 gather critical=biofilter(27%) energy=99
t=2790 A1 gather critical=biofilter(27%) energy=99
t=2829 A0 gather critical=biofilter(27%) energy=98
t=2857 A1 gather critical=biofilter(27%) energy=99
t=2902 A1 gather critical=biofilter(27%) energy=98
t=3261 A0 noop critical=biofilter(25%) energy=94
t=3299 A1 noop critical=biofilter(25%) energy=93
t=3310 A0 process critical=biofilter(25%) energy=100
t=3340 A1 process critical=biofilter(25%) energy=99
t=3385 A0 deposit critical=biofilter(24%) energy=100
t=3394 A1 deposit critical=biofilter(28%) energy=100
t=3425 A0 process critical=biofilter(32%) energy=100
t=3450 A1 process critical=biofilter(32%) energy=100
t=3512 A0 deposit critical=biofilter(32%) energy=100
t=3547 A1 deposit critical=thermal(33%) energy=100
t=3570 A0 process critical=thermal(32%) energy=100
t=3591 A1 process critical=thermal(32%) energy=100
t=3646 A0 deposit critical=thermal(32%) energy=100
t=3668 A1 deposit critical=thermal(31%) energy=100
t=3729 A0 process critical=thermal(31%) energy=100
t=3735 A1 process critical=thermal(31%) energy=100
t=3761 A0 deposit critical=thermal(30%) energy=100
t=3805 A1 deposit critical=thermal(30%) energy=100
t=3994 A0 gather critical=thermal(28%) energy=100
t=4013 A1 gather critical=thermal(28%) energy=100
t=4046 A0 gather critical=thermal(28%) energy=99
t=4047 A1 gather critical=thermal(28%) energy=99
t=4090 A0 gather critical=thermal(27%) energy=98
t=4100 A1 gather critical=thermal(27%) energy=98
t=4121 A0 gather critical=thermal(27%) energy=97
t=4180 A1 gather critical=thermal(26%) energy=97
t=4385 A0 noop critical=thermal(24%) energy=90
t=4435 A1 noop critical=thermal(24%) energy=93
t=4465 A0 process critical=thermal(23%) energy=100
t=4514 A1 process critical=thermal(23%) energy=100
t=4528 A0 deposit critical=thermal(23%) energy=100
t=4581 A0 process critical=power(23%) energy=100
t=4591 A1 deposit critical=power(23%) energy=100
t=4595 A1 process critical=power(23%) energy=100
t=4618 A0 deposit critical=power(22%) energy=100
t=4641 A0 process critical=power(22%) energy=100
t=4673 A1 deposit critical=power(21%) energy=100
t=4694 A0 deposit critical=power(21%) energy=100
t=4732 A1 process critical=power(20%) energy=100
t=4780 A0 process critical=power(20%) energy=100
t=4799 A1 deposit critical=power(19%) energy=100
t=4808 A1 process critical=power(19%) energy=100
t=4831 A0 deposit critical=power(19%) energy=100
t=4911 A1 deposit critical=power(17%) energy=100
t=5086 A0 gather critical=power(15%) energy=100
t=5118 A0 gather critical=power(14%) energy=100
t=5151 A1 gather critical=power(14%) energy=100
t=5171 A0 gather critical=power(13%) energy=99
t=5219 A1 gather critical=power(12%) energy=100
t=5248 A0 gather critical=power(12%) energy=99
t=5255 A1 gather critical=power(12%) energy=99
t=5318 A1 gather critical=power(11%) energy=99
t=5552 A0 noop critical=power(7%) energy=95
t=5582 A0 process critical=power(6%) energy=99
t=5609 A1 noop critical=power(6%) energy=93
t=5630 A1 process critical=power(6%) energy=96
t=5667 A0 deposit critical=power(5%) energy=100
t=5699 A1 deposit critical=power(11%) energy=100
t=5741 A0 process critical=power(16%) energy=100
t=5775 A1 process critical=power(15%) energy=100
t=5834 A0 deposit critical=power(14%) energy=100
t=5840 A1 deposit critical=power(20%) energy=100
t=5868 A0 process critical=power(26%) energy=100
t=5904 A1 process critical=power(25%) energy=100
t=5945 A0 deposit critical=power(25%) energy=100
t=5952 A1 deposit critical=thermal(26%) energy=100
t=5963 A0 process critical=thermal(26%) energy=100
t=5991 A1 process critical=thermal(26%) energy=100
t=6035 A0 deposit critical=thermal(26%) energy=100
t=6079 A1 deposit critical=thermal(25%) energy=100
t=6278 A0 gather critical=thermal(23%) energy=100
t=6303 A1 gather critical=thermal(23%) energy=100
t=6326 A0 gather critical=thermal(23%) energy=99
t=6369 A0 gather critical=thermal(22%) energy=98
t=6519 A1 noop critical=thermal(21%) energy=90
t=6564 A1 process critical=thermal(20%) energy=97
t=6592 A0 noop critical=thermal(20%) energy=93
t=6624 A0 process critical=thermal(20%) energy=98
t=6656 A1 deposit critical=thermal(19%) energy=100
t=6673 A0 deposit critical=thermal(21%) energy=100
t=6739 A0 process critical=thermal(25%) energy=100
t=6791 A0 deposit critical=thermal(24%) energy=100
t=6829 A0 process critical=thermal(26%) energy=100
t=6892 A1 gather critical=thermal(25%) energy=100
t=6934 A0 deposit critical=thermal(25%) energy=100
t=6973 A1 gather critical=thermal(26%) energy=99
t=7016 A1 gather critical=thermal(26%) energy=98
t=7050 A1 gather critical=thermal(26%) energy=97
t=7178 A0 gather critical=thermal(24%) energy=100
t=7209 A0 gather critical=thermal(24%) energy=99
t=7229 A0 gather critical=thermal(24%) energy=98
t=7260 A0 gather critical=thermal(23%) energy=97
t=7298 A1 noop critical=thermal(23%) energy=95
t=7368 A1 process critical=thermal(22%) energy=100
t=7421 A1 deposit critical=thermal(22%) energy=100
t=7458 A1 process critical=thermal(23%) energy=100
t=7504 A1 deposit critical=power(23%) energy=100
t=7513 A1 process critical=power(23%) energy=100
t=7573 A0 noop critical=power(22%) energy=95
t=7598 A1 deposit critical=power(21%) energy=100
t=7633 A0 process critical=power(21%) energy=100
t=7679 A1 process critical=power(20%) energy=100
t=7687 A0 deposit critical=power(20%) energy=100
t=7722 A0 process critical=power(19%) energy=100
t=7778 A1 deposit critical=power(18%) energy=100
t=7818 A0 deposit critical=power(18%) energy=100
t=7885 A0 process critical=power(17%) energy=100
t=7954 A0 deposit critical=power(16%) energy=100
t=8001 A0 process critical=power(15%) energy=100
t=8063 A1 gather critical=power(14%) energy=100
t=8096 A0 deposit critical=power(13%) energy=100
t=8135 A1 gather critical=power(13%) energy=100
t=8188 A1 gather critical=power(12%) energy=99
t=8233 A1 gather critical=power(11%) energy=99
t=8377 A0 gather critical=power(9%) energy=100
t=8407 A0 gather critical=power(8%) energy=100
t=8510 A1 noop critical=power(6%) energy=92
t=8536 A1 process critical=power(6%) energy=96
t=8596 A1 deposit critical=power(5%) energy=100
t=8617 A1 process critical=power(11%) energy=100
t=8658 A0 noop critical=power(10%) energy=92
t=8669 A1 deposit critical=power(10%) energy=100
t=8717 A0 process critical=power(15%) energy=100
t=8739 A1 process critical=power(15%) energy=100
t=8754 A0 deposit critical=power(14%) energy=100
t=8788 A0 process critical=power(20%) energy=100
t=8798 A1 deposit critical=power(20%) energy=100
t=8811 A1 process critical=thermal(24%) energy=100
t=8843 A0 deposit critical=thermal(24%) energy=100
t=8865 A1 deposit critical=thermal(23%) energy=100
t=9060 A0 gather critical=thermal(21%) energy=100
t=9104 A1 gather critical=thermal(21%) energy=100
t=9146 A0 gather critical=thermal(21%) energy=99
t=9147 A1 gather critical=thermal(21%) energy=99
t=9201 A0 gather critical=thermal(20%) energy=98
t=9223 A1 gather critical=thermal(20%) energy=98
t=9254 A0 gather critical=thermal(19%) energy=97
t=9281 A1 gather critical=thermal(19%) energy=97
t=9532 A0 noop critical=thermal(17%) energy=94
t=9566 A0 process critical=thermal(16%) energy=99
t=9567 A1 noop critical=thermal(16%) energy=90
t=9573 A1 process critical=thermal(16%) energy=91
t=9625 A0 deposit critical=thermal(16%) energy=100
t=9651 A1 deposit critical=thermal(17%) energy=100
t=9691 A0 process critical=power(19%) energy=100
t=9714 A1 process critical=power(19%) energy=100
t=9733 A0 deposit critical=power(18%) energy=100
t=9791 A0 process critical=power(17%) energy=100
t=9802 A1 deposit critical=power(17%) energy=100
t=9818 A1 process critical=power(17%) energy=100
t=9856 A0 deposit critical=power(16%) energy=100
t=9885 A1 deposit critical=power(16%) energy=100
t=9890 A0 process critical=power(16%) energy=100
t=9921 A1 process critical=power(15%) energy=100
t=9960 A0 deposit critical=power(15%) energy=100
t=9967 A1 deposit critical=power(15%) energy=100
t=10185 A0 gather critical=power(11%) energy=100
t=10221 A1 gather critical=power(10%) energy=100
t=10235 A0 gather critical=power(10%) energy=100
t=10276 A1 gather critical=power(9%) energy=100
t=10316 A0 gather critical=power(9%) energy=99
t=10356 A1 gather critical=power(8%) energy=99
t=10406 A0 gather critical=power(7%) energy=99
t=10427 A1 gather critical=power(7%) energy=99
t=10700 A0 noop critical=power(3%) energy=93
t=10723 A1 noop critical=power(2%) energy=90
t=10763 A0 process critical=power(1%) energy=100
t=10804 A1 process critical=power(1%) energy=100
t=10832 A0 deposit critical=power(0%) energy=100
t=10844 A0 process critical=power(6%) energy=100
t=10872 A1 deposit critical=power(6%) energy=100
t=10907 A1 process critical=power(7%) energy=100
t=10948 A0 deposit critical=power(6%) energy=100
t=10979 A1 deposit critical=power(8%) energy=100
t=11019 A0 process critical=power(9%) energy=100
t=11038 A1 process critical=power(9%) energy=100
t=11076 A0 deposit critical=power(8%) energy=100
t=11115 A1 deposit critical=power(10%) energy=100
t=11139 A0 process critical=power(11%) energy=100
t=11157 A1 process critical=power(11%) energy=100
t=11203 A0 deposit critical=power(10%) energy=100
t=11218 A1 deposit critical=power(12%) energy=100
t=11483 A0 gather critical=power(10%) energy=100
t=11510 A1 gather critical=power(9%) energy=100
t=11545 A0 gather critical=power(9%) energy=100
t=11586 A1 gather critical=power(8%) energy=100
t=11609 A0 gather critical=power(8%) energy=99
t=11663 A1 gather critical=power(7%) energy=99
t=11692 A0 gather critical=power(6%) energy=99
t=11729 A1 gather critical=power(6%) energy=99
t=11990 A0 noop critical=power(1%) energy=93
t=11995 A1 noop critical=power(1%) energy=92
t=12024 A0 process critical=power(1%) energy=98
t=12069 A1 process critical=power(0%) energy=100
t=12095 A0 deposit critical=power(0%) energy=100
t=12107 A0 process critical=power(4%) energy=100
t=12125 A1 deposit critical=power(4%) energy=100
t=12136 A1 process critical=power(5%) energy=100
t=12161 A0 deposit critical=power(5%) energy=100
t=12176 A0 process critical=thermal(6%) energy=100
t=12203 A1 deposit critical=thermal(6%) energy=100
t=12234 A1 process critical=thermal(6%) energy=100
t=12281 A0 deposit critical=thermal(5%) energy=100
t=12293 A1 deposit critical=thermal(5%) energy=100
t=12294 A0 process critical=thermal(5%) energy=100
t=12345 A1 process critical=thermal(5%) energy=100
t=12380 A0 deposit critical=thermal(4%) energy=100
t=12403 A1 deposit critical=thermal(4%) energy=100
t=12605 A0 gather critical=thermal(2%) energy=100
t=12635 A1 gather critical=thermal(2%) energy=100
t=12660 A0 gather critical=thermal(1%) energy=99
t=12696 A1 gather critical=thermal(1%) energy=99
t=12743 A0 gather critical=thermal(1%) energy=98
t=12789 A1 gather critical=thermal(0%) energy=98
t=12844 A1 gather critical=thermal(0%) energy=97
t=13099 A0 noop critical=thermal(0%) energy=91
t=13147 A0 process critical=thermal(0%) energy=93
t=13187 A1 noop critical=thermal(0%) energy=90
t=13214 A0 deposit critical=thermal(0%) energy=94
t=13259 A1 process critical=power(0%) energy=98
t=13293 A0 process critical=power(0%) energy=100
t=13402 A1 deposit critical=power(0%) energy=100
t=13407 A1 process critical=power(0%) energy=100
t=13426 A0 deposit critical=power(0%) energy=100
t=13442 A0 process critical=power(0%) energy=100
t=13535 A1 deposit critical=power(0%) energy=100
t=13574 A0 deposit critical=power(0%) energy=100
t=13630 A1 process critical=power(0%) energy=100
