## H. HEADER
t=0-14502 unit_id=corrected-phase12-scripted-1x-v1/heuristic_L0_k64/s29_a1 controller=heuristic condition=heuristic_L0_k64 config=level0_1x arm=k64 K=64 jitter_cv=0.5 seed=29
t=0-14502 outcome=loss survival=14502/18000 realized_gap=68.85 cv=0.53 dispatches=211 log_steps=184 deposits(bin)=54
t=0-14502 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-14502 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-14502 digest_version=1.1 est_tokens=3927 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=26 P=13 B=17 (OBS t=2016) I=100.0
t=3600 20% T=21 P=18 B=14 (OBS t=3539) I=100.0
t=5400 30% T=13 P=15 B=15 (OBS t=5500) I=100.0
t=7200 40% T=10 P=6 B=24 (OBS t=7018) I=100.0
t=9000 50% T=6 P=9 B=20 (OBS t=9007) I=100.0
t=10800 60% T=2 P=17 B=17 (OBS t=11037) I=86.6
t=12600 70% T=1 P=8 B=14 (OBS t=12537) I=68.1
t=14400 80% T=2 P=0 B=11 (OBS t=14544) I=10.2
t=1 thermal first <= 25% (controller critical= readout)
t=1259 power first <= 25% (controller critical= readout)
t=2509 power first <= 10% (controller critical= readout)
t=3431 biofilter first <= 25% (controller critical= readout)
t=8952 thermal first <= 10% (controller critical= readout)
t=10586 thermal first <= 0% (controller critical= readout)
t=13772 power first <= 0% (controller critical= readout)
t=10668 integrity first < 100 (99.90)
t=14502 integrity floor 0.00
t=14502 DEATH killing lane (last critical readout): power (0% at t=14460)

## T. TRIP/CYCLE TABLE
t=21-1807 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 752t in 5 spans
t=1807-3559 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 729t in 5 spans
t=3559-5861 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 819t in 5 spans
t=5861-7474 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 784t in 5 spans
t=7474-9688 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 966t in 5 spans (long: t=8983-9297)
t=9688-11679 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 795t in 5 spans
t=11679-13880 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 977t in 5 spans (long: t=13083-13442)
t=13880-14502 A0.C8 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-14502 A0 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'T': 16, 'P': 12, 'B/T': 4} mean_cycle=1810t idle=5822t (40.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 32, 'noop': 7, 'process': 28, 'deposit': 28}
t=57-1932 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 796t in 5 spans (long: t=1116-1371)
t=1932-4509 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1359t in 5 spans (long: t=3180-3491,t=3521-3824,t=3854-4138,t=4168-4490)
t=4509-6524 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 689t in 5 spans
t=6524-8836 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 1178t in 5 spans (long: t=7902-8251,t=8511-8817)
t=8836-10923 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 941t in 5 spans (long: t=10617-10904)
t=10923-12996 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 1047t in 4 spans (long: t=11840-12147,t=12177-12472)
t=12996-14502 A1.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x2 | deposit x2 | idle 274t in 2 spans
t=0-14502 A1 SUMMARY cycles=7 gathers/trip={4: 7} zone_lanes={'T': 12, 'P': 12, 'B/T': 4} mean_cycle=2064t idle=6321t (43.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 28, 'noop': 7, 'process': 26, 'deposit': 26}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=10586 E.2 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 noop
t=10668-10984 E.3 integrity 100.0->68.1 (declining)
t=13772 E.4 power at 0% (offline) per controller critical= readout | agents: A0 Z0 noop, A1 route>Z0 move
t=13822-14502 E.5 integrity 68.1->0.0 (declining, until end)
t=14502 E.6 end of metrics log outcome=loss
t=13441-14502 TERMINAL SEGMENT (last 15 logged steps):
t=13441 A0 process critical=thermal(2%) energy=100
t=13494 A1 gather critical=thermal(2%) energy=98
t=13582 A0 deposit critical=thermal(1%) energy=100
t=13661 A1 gather critical=power(1%) energy=97
t=13709 A0 process critical=power(1%) energy=100
t=13772 A0 deposit critical=power(0%) energy=100
t=13945 A1 noop critical=power(0%) energy=96
t=14054 A1 process critical=power(0%) energy=100
t=14091 A0 gather critical=power(0%) energy=100
t=14160 A0 gather critical=power(0%) energy=100
t=14231 A1 deposit critical=power(0%) energy=100
t=14247 A0 gather critical=power(0%) energy=99
t=14337 A1 process critical=power(0%) energy=100
t=14380 A0 gather critical=power(0%) energy=99
t=14460 A1 deposit critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=27 {'move_to': 2, 'gather': 8, 'noop': 2, 'process': 8, 'deposit': 7} bin_action_starts=21 | per-agent A0:14 A1:13
t=1800-3600 log_steps=22 {'deposit': 6, 'gather': 8, 'noop': 2, 'process': 6} bin_action_starts=18 | per-agent A0:13 A1:9
t=3600-5400 log_steps=18 {'deposit': 5, 'process': 4, 'gather': 8, 'noop': 1} bin_action_starts=15 | per-agent A0:9 A1:9
t=5400-7200 log_steps=27 {'process': 9, 'deposit': 8, 'noop': 2, 'gather': 8} bin_action_starts=21 | per-agent A0:14 A1:13
t=7200-9000 log_steps=20 {'deposit': 7, 'process': 7, 'noop': 2, 'gather': 4} bin_action_starts=14 | per-agent A0:11 A1:9
t=9000-10800 log_steps=22 {'gather': 8, 'deposit': 6, 'process': 6, 'noop': 2} bin_action_starts=17 | per-agent A0:10 A1:12
t=10800-12600 log_steps=23 {'deposit': 7, 'process': 7, 'gather': 8, 'noop': 1} bin_action_starts=19 | per-agent A0:12 A1:11
t=12600-14400 log_steps=24 {'deposit': 7, 'process': 7, 'noop': 2, 'gather': 8} bin_action_starts=18 | per-agent A0:13 A1:11
t=14400-16200 log_steps=1 {'deposit': 1} bin_action_starts=0 | per-agent A1:1
t=0-14502 critical-lane priority flips per 1000 ticks: 1000:1 3000:1 5000:1 6000:1 8000:1 13000:1
t=0-14502 gathers in a zone not serving the critical lane at dispatch: 6/60

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(20%) energy=100
t=37 A1 move_to critical=thermal(20%) energy=100
t=171 A0 gather critical=thermal(19%) energy=100
t=213 A1 gather critical=thermal(19%) energy=100
t=248 A0 gather critical=thermal(19%) energy=99
t=310 A1 gather critical=thermal(19%) energy=99
t=311 A0 gather critical=thermal(19%) energy=98
t=419 A1 gather critical=thermal(18%) energy=98
t=511 A0 gather critical=thermal(18%) energy=97
t=596 A1 gather critical=thermal(18%) energy=97
t=915 A0 noop critical=thermal(17%) energy=98
t=953 A0 process critical=thermal(16%) energy=100
t=996 A1 noop critical=thermal(16%) energy=97
t=1056 A0 deposit critical=thermal(16%) energy=100
t=1085 A1 process critical=thermal(18%) energy=100
t=1165 A0 process critical=thermal(18%) energy=100
t=1259 A1 deposit critical=power(17%) energy=100
t=1275 A0 deposit critical=power(17%) energy=100
t=1370 A1 process critical=power(17%) energy=100
t=1414 A0 process critical=power(16%) energy=100
t=1470 A1 deposit critical=power(16%) energy=100
t=1522 A0 deposit critical=power(16%) energy=100
t=1562 A1 process critical=power(15%) energy=100
t=1604 A0 process critical=power(15%) energy=100
t=1666 A1 deposit critical=power(15%) energy=100
t=1682 A0 deposit critical=power(15%) energy=100
t=1776 A1 process critical=power(14%) energy=100
t=1846 A1 deposit critical=power(14%) energy=100
t=2016 A0 gather critical=power(13%) energy=100
t=2039 A0 gather critical=power(12%) energy=100
t=2066 A0 gather critical=power(12%) energy=99
t=2191 A1 gather critical=power(12%) energy=100
t=2299 A0 gather critical=power(11%) energy=99
t=2351 A1 gather critical=power(11%) energy=100
t=2509 A1 gather critical=power(10%) energy=99
t=2597 A1 gather critical=power(9%) energy=99
t=2690 A0 noop critical=power(8%) energy=96
t=2792 A0 process critical=power(8%) energy=100
t=2880 A0 deposit critical=power(7%) energy=100
t=2881 A0 process critical=power(10%) energy=100
t=2961 A0 deposit critical=power(10%) energy=100
t=3010 A1 noop critical=power(12%) energy=93
t=3050 A0 process critical=power(12%) energy=100
t=3149 A1 process critical=power(12%) energy=100
t=3178 A0 deposit critical=power(11%) energy=100
t=3293 A0 process critical=power(14%) energy=100
t=3346 A1 deposit critical=power(13%) energy=100
t=3431 A0 deposit critical=biofilter(14%) energy=100
t=3490 A1 process critical=biofilter(14%) energy=100
t=3687 A1 deposit critical=biofilter(14%) energy=100
t=3823 A1 process critical=biofilter(13%) energy=100
t=3897 A0 gather critical=biofilter(13%) energy=100
t=3976 A1 deposit critical=biofilter(13%) energy=100
t=4031 A0 gather critical=biofilter(13%) energy=99
t=4137 A1 process critical=biofilter(13%) energy=100
t=4259 A0 gather critical=biofilter(13%) energy=99
t=4386 A1 deposit critical=biofilter(12%) energy=100
t=4434 A0 gather critical=biofilter(12%) energy=98
t=4766 A1 gather critical=biofilter(12%) energy=100
t=4818 A1 gather critical=biofilter(12%) energy=99
t=4902 A0 noop critical=biofilter(12%) energy=98
t=4967 A1 gather critical=biofilter(11%) energy=99
t=5009 A0 process critical=biofilter(11%) energy=100
t=5080 A1 gather critical=biofilter(11%) energy=98
t=5165 A0 deposit critical=biofilter(11%) energy=100
t=5280 A0 process critical=biofilter(13%) energy=100
t=5344 A0 deposit critical=biofilter(13%) energy=100
t=5423 A0 process critical=thermal(14%) energy=100
t=5500 A0 deposit critical=thermal(13%) energy=100
t=5619 A0 process critical=thermal(13%) energy=100
t=5695 A1 noop critical=thermal(13%) energy=100
t=5773 A0 deposit critical=thermal(12%) energy=100
t=5821 A1 process critical=thermal(12%) energy=100
t=5856 A1 deposit critical=thermal(12%) energy=100
t=5921 A1 process critical=thermal(12%) energy=100
t=6014 A0 gather critical=thermal(11%) energy=100
t=6118 A1 deposit critical=thermal(11%) energy=100
t=6145 A0 gather critical=thermal(11%) energy=99
t=6168 A1 process critical=thermal(11%) energy=100
t=6193 A0 gather critical=thermal(11%) energy=98
t=6232 A1 deposit critical=thermal(11%) energy=100
t=6284 A0 gather critical=power(10%) energy=97
t=6326 A1 process critical=power(10%) energy=100
t=6430 A1 deposit critical=power(9%) energy=100
t=6550 A0 noop critical=power(9%) energy=93
t=6678 A0 process critical=power(8%) energy=100
t=6731 A1 gather critical=power(8%) energy=100
t=6842 A0 deposit critical=power(7%) energy=100
t=6877 A1 gather critical=power(7%) energy=100
t=6953 A0 process critical=power(6%) energy=100
t=6954 A1 gather critical=power(6%) energy=99
t=7018 A0 deposit critical=power(6%) energy=100
t=7065 A1 gather critical=power(6%) energy=99
t=7102 A0 process critical=power(5%) energy=100
t=7271 A0 deposit critical=power(4%) energy=100
t=7290 A0 process critical=power(4%) energy=100
t=7362 A0 deposit critical=power(4%) energy=100
t=7518 A1 noop critical=power(3%) energy=100
t=7647 A1 process critical=power(2%) energy=100
t=7685 A0 gather critical=power(2%) energy=100
t=7728 A1 deposit critical=power(1%) energy=100
t=7800 A0 gather critical=power(4%) energy=100
t=7871 A1 process critical=power(4%) energy=100
t=8007 A0 gather critical=power(3%) energy=99
t=8092 A1 deposit critical=power(2%) energy=100
t=8197 A0 gather critical=power(5%) energy=99
t=8250 A1 process critical=power(4%) energy=100
t=8407 A1 deposit critical=power(3%) energy=100
t=8480 A1 process critical=power(6%) energy=100
t=8582 A0 noop critical=power(5%) energy=99
t=8659 A1 deposit critical=power(5%) energy=100
t=8758 A0 process critical=power(7%) energy=100
t=8874 A0 deposit critical=power(6%) energy=100
t=8952 A0 process critical=thermal(6%) energy=100
t=9007 A1 gather critical=thermal(6%) energy=100
t=9098 A0 deposit critical=thermal(6%) energy=100
t=9199 A1 gather critical=thermal(6%) energy=100
t=9296 A0 process critical=thermal(5%) energy=100
t=9319 A1 gather critical=thermal(5%) energy=99
t=9352 A0 deposit critical=thermal(5%) energy=100
t=9435 A1 gather critical=thermal(5%) energy=99
t=9514 A0 process critical=thermal(4%) energy=100
t=9644 A0 deposit critical=thermal(4%) energy=100
t=9842 A1 noop critical=thermal(3%) energy=95
t=9928 A0 gather critical=thermal(3%) energy=100
t=9976 A1 process critical=thermal(3%) energy=100
t=10021 A0 gather critical=thermal(2%) energy=99
t=10069 A1 deposit critical=thermal(2%) energy=100
t=10160 A0 gather critical=thermal(2%) energy=98
t=10210 A1 process critical=thermal(2%) energy=100
t=10319 A0 gather critical=thermal(1%) energy=97
t=10378 A1 deposit critical=thermal(1%) energy=100
t=10464 A1 process critical=thermal(1%) energy=100
t=10526 A1 deposit critical=thermal(1%) energy=100
t=10586 A1 process critical=thermal(0%) energy=100
t=10744 A0 noop critical=thermal(0%) energy=100
t=10824 A1 deposit critical=thermal(0%) energy=100
t=10836 A0 process critical=thermal(0%) energy=100
t=10984 A0 deposit critical=thermal(0%) energy=100
t=11037 A0 process critical=thermal(2%) energy=100
t=11168 A1 gather critical=thermal(1%) energy=100
t=11232 A0 deposit critical=thermal(1%) energy=100
t=11265 A1 gather critical=thermal(2%) energy=99
t=11301 A0 process critical=thermal(2%) energy=100
t=11321 A1 gather critical=thermal(2%) energy=98
t=11382 A0 deposit critical=thermal(2%) energy=100
t=11461 A1 gather critical=thermal(2%) energy=97
t=11544 A0 process critical=thermal(2%) energy=100
t=11644 A0 deposit critical=thermal(2%) energy=100
t=11791 A1 noop critical=thermal(2%) energy=95
t=11809 A1 process critical=thermal(2%) energy=98
t=11924 A0 gather critical=thermal(1%) energy=100
t=12023 A1 deposit critical=thermal(1%) energy=100
t=12122 A0 gather critical=thermal(2%) energy=99
t=12146 A1 process critical=thermal(2%) energy=100
t=12268 A0 gather critical=thermal(1%) energy=98
t=12339 A1 deposit critical=thermal(1%) energy=100
t=12384 A0 gather critical=thermal(2%) energy=97
t=12471 A1 process critical=thermal(1%) energy=100
t=12654 A1 deposit critical=thermal(1%) energy=100
t=12705 A1 process critical=thermal(2%) energy=100
t=12763 A0 noop critical=thermal(1%) energy=95
t=12806 A1 deposit critical=thermal(1%) energy=100
t=12878 A0 process critical=thermal(2%) energy=100
t=12997 A0 deposit critical=thermal(1%) energy=100
t=13052 A0 process critical=thermal(2%) energy=100
t=13173 A1 gather critical=thermal(2%) energy=100
t=13260 A0 deposit critical=thermal(1%) energy=100
t=13326 A1 gather critical=thermal(2%) energy=99
t=13441 A0 process critical=thermal(2%) energy=100
t=13494 A1 gather critical=thermal(2%) energy=98
t=13582 A0 deposit critical=thermal(1%) energy=100
t=13661 A1 gather critical=power(1%) energy=97
t=13709 A0 process critical=power(1%) energy=100
t=13772 A0 deposit critical=power(0%) energy=100
t=13945 A1 noop critical=power(0%) energy=96
t=14054 A1 process critical=power(0%) energy=100
t=14091 A0 gather critical=power(0%) energy=100
t=14160 A0 gather critical=power(0%) energy=100
t=14231 A1 deposit critical=power(0%) energy=100
t=14247 A0 gather critical=power(0%) energy=99
t=14337 A1 process critical=power(0%) energy=100
t=14380 A0 gather critical=power(0%) energy=99
t=14460 A1 deposit critical=power(0%) energy=100
