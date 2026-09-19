## H. HEADER
t=0-5066 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k96/s8_a1 controller=heuristic condition=heuristic_L0_k96 config=level0_1x arm=k96 K=96 jitter_cv=0.5 seed=8
t=0-5066 outcome=loss survival=5066/18000 realized_gap=115.21 cv=0.49 dispatches=44 log_steps=38 deposits(bin)=8
t=0-5066 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-5066 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-5066 digest_version=1.1 est_tokens=1407 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=12 P=12 B=16 (OBS t=2053) I=100.0
t=3600 20% T=20 P=3 B=14 (OBS t=3525) I=100.0
t=1 thermal first <= 25% (controller critical= readout)
t=2154 power first <= 25% (controller critical= readout)
t=2395 power first <= 10% (controller critical= readout)
t=4072 power first <= 0% (controller critical= readout)
t=4066 integrity first < 100 (99.90)
t=5066 integrity floor 0.00
t=5066 DEATH killing lane (last critical readout): power (0% at t=4955)

## T. TRIP/CYCLE TABLE
t=21-3571 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1934t in 5 spans (long: t=1498-1805,t=1835-2164,t=2194-2596,t=2626-3165,t=3195-3552)
t=3571-5066 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-5066 A0 SUMMARY cycles=2 gathers/trip={4: 2} zone_lanes={'T': 4, 'P': 4} mean_cycle=2522t idle=1934t (38.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 8, 'noop': 2, 'process': 4, 'deposit': 4}
t=135-3668 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1850t in 5 spans (long: t=1950-2317,t=2347-2840,t=2870-3310,t=3340-3649)
t=3668-5066 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-5066 A1 SUMMARY cycles=2 gathers/trip={4: 2} zone_lanes={'T': 4, 'P': 4} mean_cycle=2466t idle=1965t (38.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 8, 'noop': 2, 'process': 4, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=4066-5066 E.2 integrity 100.0->0.0 (declining, until end)
t=4072 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z3 noop, A1 Z3 noop
t=5066 E.4 end of metrics log outcome=loss
t=3119-5066 TERMINAL SEGMENT (last 15 logged steps):
t=3119 A1 deposit critical=power(6%) energy=100
t=3164 A0 process critical=power(6%) energy=100
t=3309 A1 process critical=power(5%) energy=100
t=3366 A0 deposit critical=power(4%) energy=100
t=3525 A1 deposit critical=power(3%) energy=100
t=3796 A0 gather critical=power(2%) energy=100
t=3855 A1 gather critical=power(1%) energy=100
t=3962 A0 gather critical=power(1%) energy=100
t=4072 A1 gather critical=power(0%) energy=100
t=4220 A0 gather critical=power(0%) energy=99
t=4298 A1 gather critical=power(0%) energy=99
t=4434 A0 gather critical=power(0%) energy=99
t=4639 A1 gather critical=power(0%) energy=99
t=4920 A0 noop critical=power(0%) energy=94
t=4955 A1 noop critical=power(0%) energy=91

## C. CONTROLLER TURN USE
t=0-1800 log_steps=12 {'move_to': 2, 'gather': 8, 'noop': 2} bin_action_starts=12 | per-agent A0:6 A1:6
t=1800-3600 log_steps=16 {'process': 8, 'deposit': 8} bin_action_starts=9 | per-agent A0:8 A1:8
t=3600-5400 log_steps=10 {'gather': 8, 'noop': 2} bin_action_starts=11 | per-agent A0:5 A1:5
t=0-5066 critical-lane priority flips per 1000 ticks: 2000:1
t=0-5066 gathers in a zone not serving the critical lane at dispatch: 0/16

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=115 A1 move_to critical=thermal(20%) energy=100
t=333 A0 gather critical=thermal(19%) energy=100
t=482 A1 gather critical=thermal(18%) energy=100
t=631 A0 gather critical=thermal(18%) energy=99
t=758 A1 gather critical=thermal(17%) energy=99
t=872 A0 gather critical=thermal(17%) energy=98
t=1001 A1 gather critical=thermal(16%) energy=98
t=1097 A0 gather critical=thermal(16%) energy=97
t=1160 A1 gather critical=thermal(16%) energy=97
t=1497 A0 noop critical=thermal(14%) energy=100
t=1678 A1 noop critical=thermal(14%) energy=100
t=1804 A0 process critical=thermal(13%) energy=100
t=1919 A1 process critical=thermal(13%) energy=100
t=2053 A0 deposit critical=thermal(12%) energy=100
t=2154 A1 deposit critical=power(12%) energy=100
t=2163 A0 process critical=power(12%) energy=100
t=2316 A1 process critical=power(11%) energy=100
t=2395 A0 deposit critical=power(10%) energy=100
t=2507 A1 deposit critical=power(10%) energy=100
t=2595 A0 process critical=power(9%) energy=100
t=2839 A1 process critical=power(8%) energy=100
t=2997 A0 deposit critical=power(7%) energy=100
t=3119 A1 deposit critical=power(6%) energy=100
t=3164 A0 process critical=power(6%) energy=100
t=3309 A1 process critical=power(5%) energy=100
t=3366 A0 deposit critical=power(4%) energy=100
t=3525 A1 deposit critical=power(3%) energy=100
t=3796 A0 gather critical=power(2%) energy=100
t=3855 A1 gather critical=power(1%) energy=100
t=3962 A0 gather critical=power(1%) energy=100
t=4072 A1 gather critical=power(0%) energy=100
t=4220 A0 gather critical=power(0%) energy=99
t=4298 A1 gather critical=power(0%) energy=99
t=4434 A0 gather critical=power(0%) energy=99
t=4639 A1 gather critical=power(0%) energy=99
t=4920 A0 noop critical=power(0%) energy=94
t=4955 A1 noop critical=power(0%) energy=91
