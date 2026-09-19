## H. HEADER
t=0-6755 unit_id=behavior-heuristic-ref-v1/heuristic_E160S130B50_k32/s1_a1 controller=heuristic condition=heuristic_E160S130B50_k32 config=econ_m160_s130_b50_1x arm=k32 K=32 jitter_cv=0.0 seed=1
t=0-6755 outcome=loss survival=6755/18000 realized_gap=51.16 cv=1.48 dispatches=133 log_steps=115 deposits(bin)=32
t=0-6755 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-6755 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6755 digest_version=1.1 est_tokens=2655 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=5 B=14 (OBS t=2018) I=100.0
t=3600 20% T=15 P=14 B=10 (OBS t=3522) I=100.0
t=5400 30% T=3 P=12 B=21 (OBS t=5506) I=76.1
t=1250 power first <= 25% (controller critical= readout)
t=2082 power first <= 10% (controller critical= readout)
t=2946 biofilter first <= 25% (controller critical= readout)
t=5026 power first <= 0% (controller critical= readout)
t=5282 thermal first <= 25% (controller critical= readout)
t=5282 thermal first <= 10% (controller critical= readout)
t=5986 thermal first <= 0% (controller critical= readout)
t=4980 integrity first < 100 (99.90)
t=6755 integrity floor 0.00
t=6755 DEATH killing lane (last critical readout): thermal (0% at t=6754)

## T. TRIP/CYCLE TABLE
t=22-1334 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=1334-2678 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=2678-4278 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 456t in 5 spans
t=4278-5686 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 432t in 5 spans
t=5686-6756 A0.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t
t=0-6755 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1347t idle=1800t (26.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 5, 'process': 16, 'deposit': 16}
t=54-1366 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 456t in 5 spans
t=1366-2710 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 456t in 5 spans
t=2710-4310 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 456t in 5 spans
t=4310-5718 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 442t in 5 spans
t=5718-6756 A1.C5 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t
t=0-6755 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 8, 'B/T': 4} mean_cycle=1340t idle=1844t (27.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=4980-5218 E.2 integrity 100.0->76.1 (declining)
t=5026 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=5986 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z2 noop, A1 Z2 noop
t=6000-6755 E.5 integrity 76.1->0.0 (declining)
t=6756 E.6 end of metrics log outcome=loss
t=5474-6755 TERMINAL SEGMENT (last 15 logged steps):
t=5474 A0 deposit critical=thermal(6%) energy=100
t=5506 A1 deposit critical=thermal(6%) energy=100
t=5538 A0 process critical=thermal(6%) energy=100
t=5570 A1 process critical=thermal(5%) energy=100
t=5602 A0 deposit critical=thermal(5%) energy=100
t=5634 A1 deposit critical=thermal(4%) energy=100
t=5858 A0 gather critical=thermal(2%) energy=88
t=5890 A1 gather critical=thermal(1%) energy=88
t=5922 A0 gather critical=thermal(1%) energy=88
t=5954 A1 gather critical=thermal(1%) energy=88
t=5986 A0 gather critical=thermal(0%) energy=87
t=6018 A1 gather critical=thermal(0%) energy=87
t=6050 A0 gather critical=thermal(0%) energy=86
t=6082 A1 gather critical=thermal(0%) energy=86
t=6754 A0 noop critical=thermal(0%) energy=91

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=26 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=20 | per-agent A0:13 A1:13
t=3600-5400 log_steps=36 {'noop': 4, 'process': 12, 'deposit': 12, 'gather': 8} bin_action_starts=24 | per-agent A0:18 A1:18
t=5400-7200 log_steps=17 {'process': 4, 'deposit': 4, 'gather': 8, 'noop': 1} bin_action_starts=16 | per-agent A0:9 A1:8
t=0-6755 critical-lane priority flips per 1000 ticks: 0:1 2000:1 3000:1 5000:1
t=0-6755 gathers in a zone not serving the critical lane at dispatch: 0/40

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=33 A1 move_to critical=thermal(40%) energy=100
t=194 A0 gather critical=thermal(38%) energy=88
t=226 A1 gather critical=thermal(37%) energy=88
t=258 A0 gather critical=thermal(37%) energy=88
t=290 A1 gather critical=thermal(37%) energy=88
t=322 A0 gather critical=thermal(36%) energy=87
t=354 A1 gather critical=thermal(36%) energy=87
t=386 A0 gather critical=thermal(35%) energy=86
t=418 A1 gather critical=thermal(35%) energy=86
t=738 A0 noop critical=thermal(31%) energy=92
t=770 A1 noop critical=thermal(31%) energy=92
t=802 A0 process critical=thermal(30%) energy=100
t=834 A1 process critical=thermal(30%) energy=100
t=866 A0 deposit critical=thermal(30%) energy=100
t=898 A1 deposit critical=power(32%) energy=100
t=930 A0 process critical=power(32%) energy=100
t=962 A1 process critical=power(31%) energy=100
t=994 A0 deposit critical=power(30%) energy=100
t=1026 A1 deposit critical=power(30%) energy=100
t=1058 A0 process critical=power(29%) energy=100
t=1090 A1 process critical=power(29%) energy=100
t=1122 A0 deposit critical=power(28%) energy=100
t=1154 A1 deposit critical=power(27%) energy=100
t=1186 A0 process critical=power(27%) energy=100
t=1218 A1 process critical=power(26%) energy=100
t=1250 A0 deposit critical=power(25%) energy=100
t=1282 A1 deposit critical=power(25%) energy=100
t=1506 A0 gather critical=power(20%) energy=86
t=1538 A1 gather critical=power(20%) energy=86
t=1570 A0 gather critical=power(19%) energy=86
t=1602 A1 gather critical=power(18%) energy=86
t=1634 A0 gather critical=power(18%) energy=86
t=1666 A1 gather critical=power(17%) energy=86
t=1698 A0 gather critical=power(17%) energy=85
t=1730 A1 gather critical=power(16%) energy=85
t=2082 A0 noop critical=power(9%) energy=90
t=2114 A1 noop critical=power(8%) energy=90
t=2146 A0 process critical=power(8%) energy=100
t=2178 A1 process critical=power(7%) energy=100
t=2210 A0 deposit critical=power(7%) energy=100
t=2242 A1 deposit critical=power(12%) energy=100
t=2274 A0 process critical=power(17%) energy=100
t=2306 A1 process critical=power(17%) energy=100
t=2338 A0 deposit critical=power(16%) energy=100
t=2370 A1 deposit critical=power(21%) energy=100
t=2402 A0 process critical=power(27%) energy=100
t=2434 A1 process critical=power(26%) energy=100
t=2466 A0 deposit critical=power(25%) energy=100
t=2498 A1 deposit critical=biofilter(26%) energy=100
t=2530 A0 process critical=biofilter(26%) energy=100
t=2562 A1 process critical=biofilter(26%) energy=100
t=2594 A0 deposit critical=biofilter(26%) energy=100
t=2626 A1 deposit critical=biofilter(26%) energy=100
t=2946 A0 gather critical=biofilter(24%) energy=81
t=2978 A1 gather critical=biofilter(24%) energy=81
t=3010 A0 gather critical=biofilter(23%) energy=80
t=3042 A1 gather critical=biofilter(23%) energy=80
t=3074 A0 gather critical=biofilter(23%) energy=80
t=3106 A1 gather critical=biofilter(23%) energy=80
t=3138 A0 gather critical=biofilter(23%) energy=79
t=3170 A1 gather critical=biofilter(23%) energy=79
t=3682 A0 noop critical=biofilter(20%) energy=90
t=3714 A1 noop critical=biofilter(19%) energy=90
t=3746 A0 process critical=biofilter(19%) energy=99
t=3778 A1 process critical=biofilter(19%) energy=99
t=3810 A0 deposit critical=biofilter(19%) energy=100
t=3842 A1 deposit critical=power(22%) energy=100
t=3874 A0 process critical=power(22%) energy=100
t=3906 A1 process critical=power(21%) energy=100
t=3938 A0 deposit critical=power(21%) energy=100
t=3970 A1 deposit critical=power(20%) energy=100
t=4002 A0 process critical=power(19%) energy=100
t=4034 A1 process critical=power(19%) energy=100
t=4066 A0 deposit critical=power(18%) energy=100
t=4098 A1 deposit critical=power(17%) energy=100
t=4130 A0 process critical=power(17%) energy=100
t=4162 A1 process critical=power(16%) energy=100
t=4194 A0 deposit critical=power(15%) energy=100
t=4226 A1 deposit critical=power(15%) energy=100
t=4450 A0 gather critical=power(10%) energy=86
t=4482 A1 gather critical=power(10%) energy=86
t=4514 A0 gather critical=power(9%) energy=86
t=4546 A1 gather critical=power(9%) energy=86
t=4578 A0 gather critical=power(8%) energy=86
t=4610 A1 gather critical=power(7%) energy=86
t=4642 A0 gather critical=power(7%) energy=85
t=4674 A1 gather critical=power(6%) energy=85
t=5026 A0 noop critical=power(0%) energy=90
t=5058 A1 noop critical=power(0%) energy=90
t=5090 A0 process critical=power(0%) energy=100
t=5122 A1 process critical=power(0%) energy=100
t=5218 A0 deposit critical=power(0%) energy=100
t=5250 A1 deposit critical=power(5%) energy=100
t=5282 A0 process critical=thermal(9%) energy=100
t=5314 A1 process critical=thermal(8%) energy=100
t=5346 A0 deposit critical=thermal(8%) energy=100
t=5378 A1 deposit critical=thermal(7%) energy=100
t=5410 A0 process critical=thermal(7%) energy=100
t=5442 A1 process critical=thermal(7%) energy=100
t=5474 A0 deposit critical=thermal(6%) energy=100
t=5506 A1 deposit critical=thermal(6%) energy=100
t=5538 A0 process critical=thermal(6%) energy=100
t=5570 A1 process critical=thermal(5%) energy=100
t=5602 A0 deposit critical=thermal(5%) energy=100
t=5634 A1 deposit critical=thermal(4%) energy=100
t=5858 A0 gather critical=thermal(2%) energy=88
t=5890 A1 gather critical=thermal(1%) energy=88
t=5922 A0 gather critical=thermal(1%) energy=88
t=5954 A1 gather critical=thermal(1%) energy=88
t=5986 A0 gather critical=thermal(0%) energy=87
t=6018 A1 gather critical=thermal(0%) energy=87
t=6050 A0 gather critical=thermal(0%) energy=86
t=6082 A1 gather critical=thermal(0%) energy=86
t=6754 A0 noop critical=thermal(0%) energy=91
