## H. HEADER
t=0-6844 unit_id=econ-screen-v1/heuristic_E133B50_k48/s5_a1 controller=heuristic condition=heuristic_E133B50_k48 config=econ_m133_b50_1x arm=k48 K=48 jitter_cv=0.5 seed=5
t=0-6844 outcome=loss survival=6844/18000 realized_gap=66.58 cv=0.79 dispatches=103 log_steps=89 deposits(bin)=24
t=0-6844 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-6844 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6844 digest_version=1.1 est_tokens=2196 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=8 B=15 (OBS t=2020) I=100.0
t=3600 20% T=16 P=11 B=12 (OBS t=3527) I=100.0
t=5400 30% T=6 P=3 B=19 (OBS t=5570) I=100.0
t=1536 power first <= 25% (controller critical= readout)
t=2427 power first <= 10% (controller critical= readout)
t=3674 biofilter first <= 25% (controller critical= readout)
t=6001 power first <= 0% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=6844 integrity floor 0.00
t=6844 DEATH killing lane (last critical readout): power (0% at t=6792)

## T. TRIP/CYCLE TABLE
t=21-1915 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 889t in 5 spans
t=1915-3817 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 860t in 5 spans
t=3817-5777 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 813t in 5 spans (long: t=5283-5571)
t=5777-6849 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-6844 A0 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'T': 4, 'P': 8, 'B/T': 4} mean_cycle=1707t idle=2562t (37.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 16, 'noop': 4, 'process': 12, 'deposit': 12}
t=41-1940 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 865t in 5 spans
t=1940-3919 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 869t in 5 spans (long: t=3456-3775)
t=3919-5778 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 689t in 5 spans (long: t=5362-5625)
t=5778-6849 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-6844 A1 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'T': 4, 'P': 8, 'B/T': 4} mean_cycle=1702t idle=2423t (35.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 16, 'noop': 3, 'process': 12, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5976-6844 E.2 integrity 100.0->0.0 (declining)
t=6001 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 Z3 move
t=6849 E.4 end of metrics log outcome=loss
t=5429-6844 TERMINAL SEGMENT (last 15 logged steps):
t=5429 A0 deposit critical=power(9%) energy=100
t=5495 A1 deposit critical=power(8%) energy=100
t=5570 A0 process critical=power(7%) energy=100
t=5624 A1 process critical=power(6%) energy=100
t=5679 A0 deposit critical=power(5%) energy=100
t=5716 A1 deposit critical=power(4%) energy=100
t=6001 A0 gather critical=power(0%) energy=100
t=6086 A1 gather critical=power(0%) energy=100
t=6127 A0 gather critical=power(0%) energy=100
t=6200 A1 gather critical=power(0%) energy=100
t=6295 A0 gather critical=power(0%) energy=99
t=6343 A1 gather critical=power(0%) energy=99
t=6417 A0 gather critical=power(0%) energy=99
t=6461 A1 gather critical=power(0%) energy=99
t=6792 A0 noop critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=28 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=20 | per-agent A0:14 A1:14
t=1800-3600 log_steps=23 {'gather': 8, 'noop': 2, 'process': 7, 'deposit': 6} bin_action_starts=19 | per-agent A0:12 A1:11
t=3600-5400 log_steps=23 {'deposit': 6, 'process': 7, 'gather': 8, 'noop': 2} bin_action_starts=19 | per-agent A0:11 A1:12
t=5400-7200 log_steps=15 {'deposit': 4, 'process': 2, 'gather': 8, 'noop': 1} bin_action_starts=14 | per-agent A0:8 A1:7
t=0-6844 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 4000:1
t=0-6844 gathers in a zone not serving the critical lane at dispatch: 0/32

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=21 A1 move_to critical=thermal(40%) energy=100
t=226 A0 gather critical=thermal(38%) energy=100
t=279 A1 gather critical=thermal(37%) energy=100
t=360 A0 gather critical=thermal(36%) energy=99
t=396 A1 gather critical=thermal(36%) energy=99
t=454 A0 gather critical=thermal(35%) energy=98
t=495 A1 gather critical=thermal(35%) energy=98
t=525 A0 gather critical=thermal(35%) energy=97
t=576 A1 gather critical=thermal(34%) energy=97
t=886 A0 noop critical=thermal(31%) energy=100
t=935 A1 noop critical=thermal(31%) energy=100
t=969 A0 process critical=thermal(30%) energy=100
t=1021 A1 process critical=thermal(30%) energy=100
t=1056 A0 deposit critical=thermal(29%) energy=100
t=1095 A1 deposit critical=power(32%) energy=100
t=1135 A0 process critical=power(31%) energy=100
t=1232 A1 process critical=power(30%) energy=100
t=1281 A0 deposit critical=power(29%) energy=100
t=1333 A1 deposit critical=power(28%) energy=100
t=1397 A0 process critical=power(27%) energy=100
t=1493 A1 process critical=power(26%) energy=100
t=1536 A0 deposit critical=power(25%) energy=100
t=1569 A1 deposit critical=power(24%) energy=100
t=1676 A0 process critical=power(23%) energy=100
t=1689 A1 process critical=power(22%) energy=100
t=1728 A0 deposit critical=power(22%) energy=100
t=1792 A1 deposit critical=power(21%) energy=100
t=2118 A0 gather critical=power(15%) energy=100
t=2171 A1 gather critical=power(14%) energy=100
t=2226 A0 gather critical=power(13%) energy=100
t=2264 A1 gather critical=power(13%) energy=100
t=2343 A0 gather critical=power(12%) energy=99
t=2427 A1 gather critical=power(10%) energy=99
t=2476 A0 gather critical=power(9%) energy=99
t=2513 A1 gather critical=power(9%) energy=99
t=2817 A0 noop critical=power(4%) energy=92
t=2857 A0 process critical=power(3%) energy=98
t=2910 A1 noop critical=power(2%) energy=97
t=2957 A0 deposit critical=power(2%) energy=100
t=3005 A1 process critical=power(7%) energy=100
t=3007 A0 process critical=power(7%) energy=100
t=3097 A1 deposit critical=power(5%) energy=100
t=3150 A0 deposit critical=power(10%) energy=100
t=3177 A1 process critical=power(16%) energy=100
t=3249 A0 process critical=power(15%) energy=100
t=3304 A1 deposit critical=power(14%) energy=100
t=3352 A0 deposit critical=power(19%) energy=100
t=3425 A1 process critical=power(24%) energy=100
t=3527 A0 process critical=power(22%) energy=100
t=3588 A1 deposit critical=power(21%) energy=100
t=3674 A0 deposit critical=biofilter(23%) energy=100
t=3774 A1 process critical=biofilter(23%) energy=100
t=3832 A1 deposit critical=biofilter(22%) energy=100
t=4100 A0 gather critical=biofilter(21%) energy=100
t=4162 A0 gather critical=biofilter(21%) energy=99
t=4269 A1 gather critical=biofilter(20%) energy=100
t=4330 A0 gather critical=biofilter(20%) energy=99
t=4396 A1 gather critical=biofilter(20%) energy=99
t=4456 A0 gather critical=biofilter(20%) energy=98
t=4463 A1 gather critical=biofilter(19%) energy=99
t=4496 A1 gather critical=biofilter(19%) energy=98
t=4824 A0 noop critical=biofilter(18%) energy=90
t=4878 A0 process critical=biofilter(18%) energy=98
t=4949 A1 noop critical=power(17%) energy=92
t=5003 A0 deposit critical=power(16%) energy=100
t=5081 A1 process critical=power(15%) energy=100
t=5127 A0 process critical=power(14%) energy=100
t=5160 A1 deposit critical=power(13%) energy=100
t=5218 A0 deposit critical=power(12%) energy=100
t=5229 A1 process critical=power(12%) energy=100
t=5252 A0 process critical=power(12%) energy=100
t=5276 A1 deposit critical=power(11%) energy=100
t=5331 A1 process critical=power(11%) energy=100
t=5429 A0 deposit critical=power(9%) energy=100
t=5495 A1 deposit critical=power(8%) energy=100
t=5570 A0 process critical=power(7%) energy=100
t=5624 A1 process critical=power(6%) energy=100
t=5679 A0 deposit critical=power(5%) energy=100
t=5716 A1 deposit critical=power(4%) energy=100
t=6001 A0 gather critical=power(0%) energy=100
t=6086 A1 gather critical=power(0%) energy=100
t=6127 A0 gather critical=power(0%) energy=100
t=6200 A1 gather critical=power(0%) energy=100
t=6295 A0 gather critical=power(0%) energy=99
t=6343 A1 gather critical=power(0%) energy=99
t=6417 A0 gather critical=power(0%) energy=99
t=6461 A1 gather critical=power(0%) energy=99
t=6792 A0 noop critical=power(0%) energy=100
