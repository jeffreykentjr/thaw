## H. HEADER
t=0-7128 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L1_k64/s22_a1 controller=heuristic condition=heuristic_L1_k64 config=level1_1x arm=k64 K=64 jitter_cv=0.5 seed=22
t=0-7128 outcome=loss survival=7128/18000 realized_gap=75.14 cv=0.66 dispatches=95 log_steps=83 deposits(bin)=24
t=0-7128 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-7128 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-7128 digest_version=1.1 est_tokens=2154 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=12 B=17 (OBS t=1595) I=100.0
t=3600 20% T=21 P=0 B=14 (OBS t=3561) I=56.5
t=5400 30% T=13 P=8 B=10 (OBS t=5560) I=56.5
t=1 thermal first <= 25% (controller critical= readout)
t=1187 power first <= 25% (controller critical= readout)
t=1846 power first <= 10% (controller critical= readout)
t=3095 power first <= 0% (controller critical= readout)
t=4553 biofilter first <= 25% (controller critical= readout)
t=3127 integrity first < 100 (99.90)
t=7128 integrity floor 0.00
t=7128 DEATH killing lane (last critical readout): power (0% at t=7064)

## T. TRIP/CYCLE TABLE
t=21-2360 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1128t in 5 spans (long: t=1511-1797,t=1959-2341)
t=2360-4625 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1013t in 5 spans (long: t=3909-4290,t=4320-4606)
t=4625-6630 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 788t in 5 spans
t=6630-7128 A0.C4 Z0>Z3 150t | gather x2 Z3(P)x2
t=0-7128 A0 SUMMARY cycles=4 gathers/trip={2: 1, 4: 3} zone_lanes={'T': 4, 'P': 6, 'B/T': 4} mean_cycle=1777t idle=2929t (41.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 14, 'noop': 3, 'process': 12, 'deposit': 12}
t=102-2512 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1185t in 5 spans (long: t=1309-1596,t=1877-2232)
t=2512-4697 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1090t in 5 spans (long: t=3880-4199)
t=4697-6824 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 809t in 5 spans
t=6824-7128 A1.C4 Z0>Z3 150t | gather x1 Z3(P)
t=0-7128 A1 SUMMARY cycles=4 gathers/trip={1: 1, 4: 3} zone_lanes={'T': 4, 'P': 5, 'B/T': 4} mean_cycle=1756t idle=3166t (44.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 13, 'noop': 3, 'process': 12, 'deposit': 12}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=3095 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=3127-3561 E.3 integrity 100.0->56.5 (declining)
t=6563-7128 E.4 integrity 56.5->0.0 (declining, until end)
t=7128 E.5 end of metrics log outcome=loss
t=6078-7128 TERMINAL SEGMENT (last 15 logged steps):
t=6078 A0 process critical=power(4%) energy=100
t=6091 A1 process critical=power(4%) energy=100
t=6164 A0 deposit critical=power(3%) energy=100
t=6209 A1 deposit critical=power(3%) energy=100
t=6250 A0 process critical=power(3%) energy=100
t=6327 A1 process critical=power(2%) energy=100
t=6333 A0 deposit critical=power(2%) energy=100
t=6338 A0 process critical=power(2%) energy=100
t=6455 A1 deposit critical=power(1%) energy=100
t=6523 A0 deposit critical=power(0%) energy=100
t=6568 A1 process critical=power(0%) energy=100
t=6697 A1 deposit critical=power(0%) energy=100
t=6845 A0 gather critical=power(0%) energy=100
t=6919 A0 gather critical=power(0%) energy=100
t=7064 A1 gather critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=21 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 5, 'deposit': 4} bin_action_starts=17 | per-agent A0:11 A1:10
t=1800-3600 log_steps=19 {'process': 4, 'deposit': 5, 'gather': 8, 'noop': 2} bin_action_starts=16 | per-agent A0:10 A1:9
t=3600-5400 log_steps=22 {'process': 7, 'deposit': 7, 'gather': 8} bin_action_starts=19 | per-agent A0:10 A1:12
t=5400-7200 log_steps=21 {'noop': 2, 'process': 8, 'deposit': 8, 'gather': 3} bin_action_starts=13 | per-agent A0:11 A1:10
t=0-7128 critical-lane priority flips per 1000 ticks: 1000:1 4000:1 5000:1
t=0-7128 gathers in a zone not serving the critical lane at dispatch: 4/27

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=82 A1 move_to critical=thermal(20%) energy=100
t=320 A0 gather critical=thermal(19%) energy=100
t=401 A1 gather critical=thermal(18%) energy=100
t=472 A0 gather critical=thermal(18%) energy=99
t=551 A1 gather critical=thermal(18%) energy=99
t=598 A0 gather critical=thermal(18%) energy=98
t=638 A1 gather critical=thermal(18%) energy=98
t=720 A0 gather critical=thermal(17%) energy=97
t=769 A1 gather critical=thermal(17%) energy=97
t=1092 A0 noop critical=thermal(16%) energy=96
t=1187 A1 noop critical=power(16%) energy=100
t=1222 A0 process critical=power(15%) energy=100
t=1278 A1 process critical=power(15%) energy=100
t=1361 A0 deposit critical=power(14%) energy=100
t=1450 A1 deposit critical=power(13%) energy=100
t=1480 A0 process critical=power(13%) energy=100
t=1595 A1 process critical=power(12%) energy=100
t=1638 A0 deposit critical=power(12%) energy=100
t=1742 A1 deposit critical=power(11%) energy=100
t=1796 A0 process critical=power(11%) energy=100
t=1846 A1 process critical=power(10%) energy=100
t=1868 A0 deposit critical=power(10%) energy=100
t=1928 A0 process critical=power(10%) energy=100
t=2072 A1 deposit critical=power(8%) energy=100
t=2115 A0 deposit critical=power(8%) energy=100
t=2231 A1 process critical=power(7%) energy=100
t=2391 A1 deposit critical=power(6%) energy=100
t=2603 A0 gather critical=power(4%) energy=100
t=2657 A0 gather critical=power(4%) energy=100
t=2703 A1 gather critical=power(3%) energy=100
t=2805 A0 gather critical=power(3%) energy=99
t=2881 A1 gather critical=power(2%) energy=100
t=3016 A0 gather critical=power(1%) energy=99
t=3095 A1 gather critical=power(0%) energy=99
t=3182 A1 gather critical=power(0%) energy=99
t=3383 A0 noop critical=power(0%) energy=96
t=3433 A0 process critical=power(0%) energy=100
t=3467 A1 noop critical=power(0%) energy=95
t=3561 A0 deposit critical=power(0%) energy=100
t=3612 A1 process critical=power(3%) energy=100
t=3717 A0 process critical=power(2%) energy=100
t=3748 A1 deposit critical=power(2%) energy=100
t=3803 A0 deposit critical=power(4%) energy=100
t=3849 A1 process critical=power(7%) energy=100
t=3878 A0 process critical=power(6%) energy=100
t=4034 A1 deposit critical=power(5%) energy=100
t=4155 A0 deposit critical=power(7%) energy=100
t=4198 A1 process critical=power(10%) energy=100
t=4289 A0 process critical=power(9%) energy=100
t=4293 A1 deposit critical=power(9%) energy=100
t=4399 A1 process critical=power(11%) energy=100
t=4500 A0 deposit critical=power(10%) energy=100
t=4553 A1 deposit critical=biofilter(12%) energy=100
t=4900 A0 gather critical=biofilter(12%) energy=100
t=4950 A1 gather critical=biofilter(11%) energy=100
t=5041 A0 gather critical=biofilter(11%) energy=99
t=5108 A1 gather critical=biofilter(11%) energy=99
t=5180 A0 gather critical=power(11%) energy=99
t=5188 A1 gather critical=power(11%) energy=99
t=5239 A0 gather critical=power(11%) energy=98
t=5290 A1 gather critical=power(10%) energy=98
t=5702 A0 noop critical=power(7%) energy=92
t=5787 A1 noop critical=power(6%) energy=96
t=5820 A0 process critical=power(6%) energy=100
t=5842 A1 process critical=power(6%) energy=100
t=5900 A0 deposit critical=power(5%) energy=100
t=6017 A1 deposit critical=power(4%) energy=100
t=6078 A0 process critical=power(4%) energy=100
t=6091 A1 process critical=power(4%) energy=100
t=6164 A0 deposit critical=power(3%) energy=100
t=6209 A1 deposit critical=power(3%) energy=100
t=6250 A0 process critical=power(3%) energy=100
t=6327 A1 process critical=power(2%) energy=100
t=6333 A0 deposit critical=power(2%) energy=100
t=6338 A0 process critical=power(2%) energy=100
t=6455 A1 deposit critical=power(1%) energy=100
t=6523 A0 deposit critical=power(0%) energy=100
t=6568 A1 process critical=power(0%) energy=100
t=6697 A1 deposit critical=power(0%) energy=100
t=6845 A0 gather critical=power(0%) energy=100
t=6919 A0 gather critical=power(0%) energy=100
t=7064 A1 gather critical=power(0%) energy=100
