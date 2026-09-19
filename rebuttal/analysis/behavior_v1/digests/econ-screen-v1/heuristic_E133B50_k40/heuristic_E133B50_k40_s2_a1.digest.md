## H. HEADER
t=0-9902 unit_id=econ-screen-v1/heuristic_E133B50_k40/s2_a1 controller=heuristic condition=heuristic_E133B50_k40 config=econ_m133_b50_1x arm=k40 K=40 jitter_cv=0.5 seed=2
t=0-9902 outcome=loss survival=9902/18000 realized_gap=50.11 cv=0.77 dispatches=198 log_steps=172 deposits(bin)=49
t=0-9902 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-9902 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-9902 digest_version=1.1 est_tokens=3534 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=8 B=15 (OBS t=2033) I=100.0
t=3600 20% T=16 P=20 B=12 (OBS t=3506) I=100.0
t=5400 30% T=10 P=4 B=23 (OBS t=5517) I=100.0
t=7200 40% T=8 P=5 B=20 (OBS t=7008) I=11.0
t=9000 50% T=7 P=6 B=15 (OBS t=9031) I=11.0
t=1516 power first <= 25% (controller critical= readout)
t=3573 biofilter first <= 25% (controller critical= readout)
t=4284 thermal first <= 25% (controller critical= readout)
t=5363 power first <= 10% (controller critical= readout)
t=6069 power first <= 0% (controller critical= readout)
t=7649 thermal first <= 10% (controller critical= readout)
t=5976 integrity first < 100 (99.90)
t=9902 integrity floor 0.00
t=9902 DEATH killing lane (last critical readout): power (0% at t=9873)

## T. TRIP/CYCLE TABLE
t=21-1211 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 469t in 5 spans
t=1211-2587 A0.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 499t in 5 spans
t=2587-4503 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 790t in 5 spans
t=4503-5876 A0.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 555t in 5 spans
t=5876-7483 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 579t in 5 spans (long: t=7094-7363)
t=7483-8974 A0.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 712t in 5 spans
t=8974-9903 A0.C7 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x2 | deposit x1 | idle 111t in 1 spans
t=0-9902 A0 SUMMARY cycles=7 gathers/trip={4: 7} zone_lanes={'T': 16, 'P': 8, 'B/T': 4} mean_cycle=1412t idle=3715t (37.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 28, 'noop': 7, 'process': 26, 'deposit': 25}
t=108-1274 A1.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 500t in 5 spans
t=1274-2640 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 503t in 5 spans
t=2640-4600 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | deposit x4 | idle 828t in 5 spans (long: t=3761-4017)
t=4600-5970 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 567t in 5 spans
t=5970-7554 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | deposit x4 | idle 595t in 5 spans
t=7554-9051 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | deposit x4 | idle 739t in 5 spans
t=9051-9903 A1.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x1 | idle 105t in 1 spans
t=0-9902 A1 SUMMARY cycles=7 gathers/trip={4: 7} zone_lanes={'T': 12, 'P': 12, 'B/T': 4} mean_cycle=1399t idle=3925t (39.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={'move_to': 1, 'gather': 28, 'noop': 7, 'process': 25, 'deposit': 24}

## E. EVENT LOG
t=0 E.1 warn: 12 ticks elapsed between dispatch observations; interrupt penalties may be undercounted in realtime mode (reward not parity-comparable with the harness path)
t=5976-6865 E.2 integrity 100.0->11.0 (declining)
t=6069 E.3 power at 0% (offline) per controller critical= readout | agents: A0 Z3 move, A1 route>Z3 move
t=9792-9902 E.4 integrity 11.0->0.0 (declining)
t=9903 E.5 end of metrics log outcome=loss
t=8977-9902 TERMINAL SEGMENT (last 15 logged steps):
t=8977 A1 deposit critical=thermal(12%) energy=100
t=9138 A0 gather critical=power(11%) energy=100
t=9185 A0 gather critical=power(10%) energy=99
t=9259 A1 gather critical=power(9%) energy=100
t=9318 A0 gather critical=power(8%) energy=98
t=9326 A1 gather critical=power(8%) energy=100
t=9365 A0 gather critical=power(7%) energy=97
t=9401 A1 gather critical=power(6%) energy=99
t=9433 A1 gather critical=power(6%) energy=99
t=9639 A0 noop critical=power(3%) energy=93
t=9657 A0 process critical=power(2%) energy=96
t=9693 A0 deposit critical=power(2%) energy=100
t=9768 A1 noop critical=power(0%) energy=100
t=9798 A0 process critical=power(0%) energy=100
t=9873 A1 process critical=power(0%) energy=100

## C. CONTROLLER TURN USE
t=0-1800 log_steps=36 {'move_to': 2, 'gather': 16, 'noop': 2, 'process': 8, 'deposit': 8} bin_action_starts=32 | per-agent A0:18 A1:18
t=1800-3600 log_steps=27 {'noop': 3, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=20 | per-agent A0:14 A1:13
t=3600-5400 log_steps=31 {'noop': 3, 'process': 11, 'deposit': 9, 'gather': 8} bin_action_starts=23 | per-agent A0:16 A1:15
t=5400-7200 log_steps=32 {'deposit': 11, 'process': 11, 'gather': 8, 'noop': 2} bin_action_starts=23 | per-agent A0:15 A1:17
t=7200-9000 log_steps=32 {'deposit': 12, 'process': 10, 'gather': 8, 'noop': 2} bin_action_starts=23 | per-agent A0:16 A1:16
t=9000-10800 log_steps=14 {'gather': 8, 'noop': 2, 'process': 3, 'deposit': 1} bin_action_starts=14 | per-agent A0:8 A1:6
t=0-9902 critical-lane priority flips per 1000 ticks: 0:2 2000:1 3000:1 4000:1 7000:1 9000:1
t=0-9902 gathers in a zone not serving the critical lane at dispatch: 11/56

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(40%) energy=100
t=88 A1 move_to critical=thermal(39%) energy=100
t=163 A0 gather critical=thermal(38%) energy=100
t=206 A0 gather critical=thermal(38%) energy=99
t=263 A1 gather critical=thermal(37%) energy=100
t=275 A0 gather critical=thermal(37%) energy=98
t=307 A1 gather critical=thermal(37%) energy=99
t=332 A0 gather critical=thermal(37%) energy=97
t=351 A1 gather critical=thermal(36%) energy=98
t=404 A1 gather critical=thermal(36%) energy=97
t=602 A0 noop critical=thermal(34%) energy=95
t=634 A1 noop critical=thermal(34%) energy=90
t=659 A0 process critical=thermal(33%) energy=100
t=704 A1 process critical=thermal(33%) energy=100
t=749 A0 deposit critical=thermal(33%) energy=100
t=790 A1 deposit critical=thermal(36%) energy=100
t=813 A0 process critical=biofilter(36%) energy=100
t=857 A1 process critical=power(36%) energy=100
t=866 A0 deposit critical=power(36%) energy=100
t=935 A0 process critical=power(35%) energy=100
t=950 A1 deposit critical=power(34%) energy=100
t=986 A1 process critical=power(34%) energy=100
t=1026 A0 deposit critical=power(33%) energy=100
t=1070 A1 deposit critical=power(32%) energy=100
t=1105 A0 process critical=power(32%) energy=100
t=1155 A1 process critical=power(31%) energy=100
t=1156 A0 deposit critical=power(31%) energy=100
t=1225 A1 deposit critical=power(30%) energy=100
t=1420 A0 gather critical=power(27%) energy=100
t=1516 A1 gather critical=power(25%) energy=100
t=1568 A0 gather critical=power(24%) energy=100
t=1605 A1 gather critical=power(24%) energy=100
t=1646 A0 gather critical=power(23%) energy=99
t=1654 A1 gather critical=power(23%) energy=99
t=1670 A0 gather critical=power(23%) energy=99
t=1716 A1 gather critical=power(22%) energy=99
t=1948 A0 noop critical=power(18%) energy=91
t=1975 A0 process critical=power(18%) energy=95
t=1997 A1 noop critical=power(17%) energy=92
t=2033 A1 process critical=power(17%) energy=97
t=2050 A0 deposit critical=power(16%) energy=100
t=2093 A0 process critical=power(22%) energy=100
t=2150 A1 deposit critical=power(21%) energy=100
t=2186 A0 deposit critical=power(26%) energy=100
t=2215 A1 process critical=biofilter(30%) energy=100
t=2268 A0 process critical=biofilter(30%) energy=100
t=2299 A1 deposit critical=biofilter(29%) energy=100
t=2354 A0 deposit critical=biofilter(29%) energy=100
t=2385 A1 process critical=biofilter(29%) energy=100
t=2455 A0 process critical=biofilter(29%) energy=100
t=2487 A1 deposit critical=biofilter(29%) energy=100
t=2503 A0 deposit critical=biofilter(28%) energy=100
t=2542 A1 process critical=biofilter(28%) energy=100
t=2585 A1 deposit critical=biofilter(28%) energy=100
t=2844 A0 gather critical=biofilter(27%) energy=100
t=2895 A1 gather critical=biofilter(27%) energy=100
t=2928 A0 gather critical=biofilter(27%) energy=99
t=2968 A1 gather critical=biofilter(26%) energy=99
t=3001 A0 gather critical=biofilter(26%) energy=99
t=3032 A1 gather critical=biofilter(26%) energy=99
t=3059 A0 gather critical=biofilter(26%) energy=98
t=3105 A1 gather critical=biofilter(26%) energy=98
t=3573 A0 noop critical=biofilter(24%) energy=96
t=3632 A1 noop critical=biofilter(23%) energy=96
t=3676 A0 process critical=biofilter(23%) energy=100
t=3730 A1 process critical=biofilter(23%) energy=100
t=3796 A0 deposit critical=biofilter(23%) energy=100
t=3879 A1 deposit critical=biofilter(26%) energy=100
t=3944 A0 process critical=thermal(29%) energy=100
t=4016 A1 process critical=thermal(28%) energy=100
t=4061 A0 deposit critical=thermal(27%) energy=100
t=4116 A1 deposit critical=thermal(27%) energy=100
t=4158 A0 process critical=thermal(26%) energy=100
t=4203 A1 process critical=thermal(26%) energy=100
t=4232 A0 deposit critical=thermal(26%) energy=100
t=4284 A0 process critical=thermal(25%) energy=100
t=4352 A1 deposit critical=thermal(24%) energy=100
t=4388 A0 deposit critical=thermal(24%) energy=100
t=4432 A1 process critical=thermal(24%) energy=100
t=4522 A1 deposit critical=thermal(23%) energy=100
t=4657 A0 gather critical=thermal(21%) energy=100
t=4711 A0 gather critical=power(21%) energy=99
t=4763 A1 gather critical=power(20%) energy=100
t=4824 A0 gather critical=power(19%) energy=98
t=4868 A1 gather critical=power(18%) energy=99
t=4911 A0 gather critical=power(17%) energy=97
t=4918 A1 gather critical=power(17%) energy=98
t=5006 A1 gather critical=power(16%) energy=97
t=5181 A0 noop critical=power(13%) energy=90
t=5206 A0 process critical=power(13%) energy=94
t=5263 A1 noop critical=power(12%) energy=91
t=5316 A0 deposit critical=power(11%) energy=100
t=5363 A1 process critical=power(10%) energy=100
t=5396 A0 process critical=power(10%) energy=100
t=5419 A1 deposit critical=power(9%) energy=100
t=5449 A1 process critical=power(9%) energy=100
t=5478 A0 deposit critical=power(8%) energy=100
t=5517 A0 process critical=power(8%) energy=100
t=5572 A1 deposit critical=power(7%) energy=100
t=5608 A0 deposit critical=power(6%) energy=100
t=5632 A1 process critical=power(6%) energy=100
t=5659 A0 process critical=power(5%) energy=100
t=5724 A1 deposit critical=power(4%) energy=100
t=5767 A0 deposit critical=power(3%) energy=100
t=5811 A1 process critical=power(3%) energy=100
t=5908 A1 deposit critical=power(1%) energy=100
t=6069 A0 gather critical=power(0%) energy=100
t=6107 A0 gather critical=power(0%) energy=100
t=6206 A1 gather critical=power(0%) energy=100
t=6220 A0 gather critical=power(0%) energy=99
t=6262 A1 gather critical=power(0%) energy=100
t=6324 A0 gather critical=power(0%) energy=99
t=6364 A1 gather critical=power(0%) energy=99
t=6445 A1 gather critical=power(0%) energy=99
t=6675 A0 noop critical=power(0%) energy=93
t=6707 A0 process critical=power(0%) energy=98
t=6752 A1 noop critical=power(0%) energy=95
t=6790 A1 process critical=power(0%) energy=100
t=6865 A0 deposit critical=power(0%) energy=100
t=6912 A1 deposit critical=power(5%) energy=100
t=6954 A0 process critical=power(11%) energy=100
t=7008 A1 process critical=power(10%) energy=100
t=7026 A0 deposit critical=power(9%) energy=100
t=7063 A0 process critical=power(15%) energy=100
t=7092 A1 deposit critical=power(14%) energy=100
t=7159 A1 process critical=thermal(14%) energy=100
t=7209 A0 deposit critical=thermal(14%) energy=100
t=7291 A1 deposit critical=thermal(13%) energy=100
t=7362 A0 process critical=thermal(12%) energy=100
t=7395 A1 process critical=thermal(12%) energy=100
t=7413 A0 deposit critical=thermal(12%) energy=100
t=7497 A1 deposit critical=thermal(11%) energy=100
t=7649 A0 gather critical=thermal(10%) energy=100
t=7697 A1 gather critical=thermal(9%) energy=100
t=7743 A0 gather critical=thermal(9%) energy=99
t=7765 A1 gather critical=thermal(8%) energy=99
t=7766 A0 gather critical=thermal(8%) energy=98
t=7801 A1 gather critical=thermal(8%) energy=98
t=7828 A0 gather critical=thermal(8%) energy=97
t=7857 A1 gather critical=thermal(7%) energy=97
t=8122 A0 noop critical=thermal(5%) energy=92
t=8172 A1 noop critical=thermal(4%) energy=94
t=8228 A0 process critical=thermal(4%) energy=100
t=8243 A1 process critical=thermal(4%) energy=100
t=8305 A0 deposit critical=thermal(3%) energy=100
t=8347 A1 deposit critical=thermal(7%) energy=100
t=8367 A0 process critical=thermal(8%) energy=100
t=8419 A1 process critical=thermal(8%) energy=100
t=8466 A0 deposit critical=thermal(7%) energy=100
t=8532 A1 deposit critical=thermal(9%) energy=100
t=8587 A0 process critical=thermal(10%) energy=100
t=8634 A1 process critical=thermal(10%) energy=100
t=8641 A0 deposit critical=thermal(10%) energy=100
t=8715 A0 process critical=thermal(11%) energy=100
t=8785 A1 deposit critical=thermal(10%) energy=100
t=8841 A0 deposit critical=thermal(12%) energy=100
t=8890 A1 process critical=thermal(13%) energy=100
t=8977 A1 deposit critical=thermal(12%) energy=100
t=9138 A0 gather critical=power(11%) energy=100
t=9185 A0 gather critical=power(10%) energy=99
t=9259 A1 gather critical=power(9%) energy=100
t=9318 A0 gather critical=power(8%) energy=98
t=9326 A1 gather critical=power(8%) energy=100
t=9365 A0 gather critical=power(7%) energy=97
t=9401 A1 gather critical=power(6%) energy=99
t=9433 A1 gather critical=power(6%) energy=99
t=9639 A0 noop critical=power(3%) energy=93
t=9657 A0 process critical=power(2%) energy=96
t=9693 A0 deposit critical=power(2%) energy=100
t=9768 A1 noop critical=power(0%) energy=100
t=9798 A0 process critical=power(0%) energy=100
t=9873 A1 process critical=power(0%) energy=100
