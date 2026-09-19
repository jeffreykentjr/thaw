## H. HEADER
t=0-8440 unit_id=econ-screen-v1/heuristic_E133B50_k64/s29_a1 controller=heuristic condition=heuristic_E133B50_k64 config=econ_m133_b50_1x arm=k64 K=64 jitter_cv=0.5 seed=29
t=0-8440 outcome=loss survival=8440/18000 realized_gap=68.90 cv=0.56 dispatches=123 log_steps=107 deposits(bin)=30
t=0-8440 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-8440 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-8440 digest_version=1.1 est_tokens=2540 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=8 B=15 (OBS t=2016) I=100.0
t=3600 20% T=16 P=11 B=12 (OBS t=3539) I=100.0
t=5400 30% T=7 P=10 B=7 (OBS t=5500) I=100.0
t=7200 40% T=4 P=3 B=10 (OBS t=7018) I=100.0
t=1522 power first <= 25% (controller critical= readout)
t=2509 power first <= 10% (controller critical= readout)
t=3823 biofilter first <= 25% (controller critical= readout)
t=5233 thermal first <= 25% (controller critical= readout)
t=5773 thermal first <= 10% (controller critical= readout)
t=7454 power first <= 0% (controller critical= readout)
t=7440 integrity first < 100 (99.90)
t=8440 integrity floor 0.00
t=8440 DEATH killing lane (last critical readout): power (0% at t=8298)

## T. TRIP/CYCLE TABLE
t=21-1807 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 752t in 5 spans
t=1807-3559 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 729t in 5 spans
t=3559-5861 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 903t in 5 spans
t=5861-7538 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 848t in 5 spans
t=7538-8441 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-8440 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 8, 'P': 12} mean_cycle=1684t idle=3232t (38.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 20, 'noop': 4, 'process': 16, 'deposit': 16}
t=57-1932 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 796t in 5 spans (long: t=1116-1371)
t=1932-4509 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1359t in 5 spans (long: t=3180-3491,t=3521-3824,t=3854-4138,t=4168-4490)
t=4509-6524 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 689t in 5 spans
t=6524-8441 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x3 | deposit x2 | idle 606t in 3 spans
t=0-8440 A1 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'T': 8, 'P': 4, 'B/T': 4} mean_cycle=2096t idle=3487t (41.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 16, 'noop': 4, 'process': 15, 'deposit': 14}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=7440-8440 E.2 integrity 100.0->0.0 (declining)
t=7454 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 Z0 move
t=8441 E.4 end of metrics log outcome=loss
t=7065-8440 TERMINAL SEGMENT (last 15 logged steps):
t=7065 A1 gather critical=power(6%) energy=97
t=7102 A0 process critical=power(6%) energy=100
t=7271 A0 deposit critical=power(3%) energy=100
t=7290 A0 process critical=power(2%) energy=100
t=7362 A0 deposit critical=power(1%) energy=100
t=7454 A1 noop critical=power(0%) energy=100
t=7647 A1 process critical=power(0%) energy=100
t=7728 A0 gather critical=power(0%) energy=100
t=7800 A1 deposit critical=power(0%) energy=100
t=7871 A0 gather critical=power(0%) energy=100
t=8007 A1 process critical=power(0%) energy=100
t=8092 A0 gather critical=power(0%) energy=99
t=8197 A1 deposit critical=power(0%) energy=100
t=8250 A0 gather critical=power(0%) energy=99
t=8298 A1 process critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=27 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 7} bin_action_starts=21 | per-agent A0:14 A1:13
t=1800-3600 log_steps=22 {'deposit': 6, 'gather': 8, 'noop': 2, 'process': 6} bin_action_starts=18 | per-agent A0:13 A1:9
t=3600-5400 log_steps=18 {'deposit': 5, 'process': 4, 'gather': 8, 'noop': 1} bin_action_starts=15 | per-agent A0:9 A1:9
t=5400-7200 log_steps=27 {'process': 9, 'deposit': 8, 'noop': 2, 'gather': 8} bin_action_starts=21 | per-agent A0:14 A1:13
t=7200-9000 log_steps=13 {'deposit': 4, 'process': 4, 'noop': 1, 'gather': 4} bin_action_starts=10 | per-agent A0:7 A1:6
t=0-8440 critical-lane priority flips per 1000 ticks: 1000:1 3000:2 4000:2 5000:3 6000:2
t=0-8440 gathers in a zone not serving the critical lane at dispatch: 9/36

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=37 A1 move_to critical=thermal(40%) energy=100
t=171 A0 gather critical=thermal(38%) energy=100
t=213 A1 gather critical=thermal(38%) energy=100
t=248 A0 gather critical=thermal(38%) energy=99
t=310 A1 gather critical=thermal(37%) energy=99
t=311 A0 gather critical=thermal(37%) energy=98
t=419 A1 gather critical=thermal(36%) energy=98
t=511 A0 gather critical=thermal(35%) energy=97
t=596 A1 gather critical=thermal(34%) energy=97
t=915 A0 noop critical=thermal(31%) energy=98
t=953 A0 process critical=thermal(30%) energy=100
t=996 A1 noop critical=thermal(30%) energy=97
t=1056 A0 deposit critical=thermal(29%) energy=100
t=1085 A1 process critical=power(32%) energy=100
t=1165 A0 process critical=power(31%) energy=100
t=1259 A1 deposit critical=power(29%) energy=100
t=1275 A0 deposit critical=power(29%) energy=100
t=1370 A1 process critical=power(28%) energy=100
t=1414 A0 process critical=power(27%) energy=100
t=1470 A1 deposit critical=power(26%) energy=100
t=1522 A0 deposit critical=power(25%) energy=100
t=1562 A1 process critical=power(24%) energy=100
t=1604 A0 process critical=power(24%) energy=100
t=1666 A1 deposit critical=power(23%) energy=100
t=1682 A0 deposit critical=power(22%) energy=100
t=1776 A1 process critical=power(21%) energy=100
t=1846 A1 deposit critical=power(20%) energy=100
t=2016 A0 gather critical=power(17%) energy=100
t=2039 A0 gather critical=power(17%) energy=100
t=2066 A0 gather critical=power(16%) energy=99
t=2191 A1 gather critical=power(14%) energy=100
t=2299 A0 gather critical=power(12%) energy=99
t=2351 A1 gather critical=power(11%) energy=100
t=2509 A1 gather critical=power(9%) energy=99
t=2597 A1 gather critical=power(7%) energy=99
t=2690 A0 noop critical=power(6%) energy=96
t=2792 A0 process critical=power(4%) energy=100
t=2880 A0 deposit critical=power(3%) energy=100
t=2881 A0 process critical=power(9%) energy=100
t=2961 A0 deposit critical=power(7%) energy=100
t=3010 A1 noop critical=power(13%) energy=93
t=3050 A0 process critical=power(12%) energy=100
t=3149 A1 process critical=power(10%) energy=100
t=3178 A0 deposit critical=power(10%) energy=100
t=3293 A0 process critical=power(14%) energy=100
t=3346 A1 deposit critical=power(13%) energy=100
t=3431 A0 deposit critical=power(18%) energy=100
t=3490 A1 process critical=power(23%) energy=100
t=3687 A1 deposit critical=power(20%) energy=100
t=3823 A1 process critical=biofilter(22%) energy=100
t=3897 A0 gather critical=biofilter(22%) energy=100
t=3976 A1 deposit critical=power(21%) energy=100
t=4031 A0 gather critical=biofilter(21%) energy=100
t=4137 A1 process critical=biofilter(21%) energy=100
t=4259 A0 gather critical=biofilter(20%) energy=99
t=4386 A1 deposit critical=biofilter(20%) energy=100
t=4434 A0 gather critical=biofilter(20%) energy=99
t=4766 A1 gather critical=biofilter(18%) energy=100
t=4818 A0 noop critical=biofilter(18%) energy=100
t=4902 A1 gather critical=biofilter(17%) energy=99
t=4967 A0 process critical=power(17%) energy=100
t=5009 A1 gather critical=power(16%) energy=99
t=5080 A0 deposit critical=power(15%) energy=100
t=5165 A1 gather critical=biofilter(16%) energy=98
t=5233 A0 process critical=thermal(16%) energy=100
t=5344 A0 deposit critical=thermal(15%) energy=100
t=5423 A0 process critical=thermal(14%) energy=100
t=5500 A0 deposit critical=thermal(13%) energy=100
t=5619 A0 process critical=thermal(12%) energy=100
t=5695 A1 noop critical=thermal(11%) energy=100
t=5773 A0 deposit critical=thermal(10%) energy=100
t=5821 A1 process critical=thermal(10%) energy=100
t=5856 A1 deposit critical=thermal(9%) energy=100
t=5921 A1 process critical=biofilter(13%) energy=100
t=6014 A0 gather critical=biofilter(12%) energy=100
t=6118 A1 deposit critical=biofilter(12%) energy=100
t=6145 A0 gather critical=thermal(13%) energy=99
t=6168 A1 process critical=thermal(12%) energy=100
t=6193 A0 gather critical=thermal(12%) energy=98
t=6232 A1 deposit critical=thermal(12%) energy=100
t=6284 A0 gather critical=thermal(11%) energy=97
t=6326 A1 process critical=thermal(11%) energy=100
t=6430 A1 deposit critical=thermal(10%) energy=100
t=6550 A0 noop critical=thermal(9%) energy=93
t=6678 A0 process critical=thermal(7%) energy=100
t=6731 A1 gather critical=thermal(7%) energy=100
t=6842 A0 deposit critical=thermal(6%) energy=100
t=6877 A1 gather critical=power(9%) energy=99
t=6953 A0 process critical=power(8%) energy=100
t=6954 A1 gather critical=power(8%) energy=98
t=7018 A0 deposit critical=power(7%) energy=100
t=7065 A1 gather critical=power(6%) energy=97
t=7102 A0 process critical=power(6%) energy=100
t=7271 A0 deposit critical=power(3%) energy=100
t=7290 A0 process critical=power(2%) energy=100
t=7362 A0 deposit critical=power(1%) energy=100
t=7454 A1 noop critical=power(0%) energy=100
t=7647 A1 process critical=power(0%) energy=100
t=7728 A0 gather critical=power(0%) energy=100
t=7800 A1 deposit critical=power(0%) energy=100
t=7871 A0 gather critical=power(0%) energy=100
t=8007 A1 process critical=power(0%) energy=100
t=8092 A0 gather critical=power(0%) energy=99
t=8197 A1 deposit critical=power(0%) energy=100
t=8250 A0 gather critical=power(0%) energy=99
t=8298 A1 process critical=power(0%) energy=100
