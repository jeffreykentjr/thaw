## H. HEADER
t=0-3500 unit_id=behavior-heuristic-ref-v1/heuristic_LATSTRESS_k4/s2_a1 controller=heuristic condition=heuristic_LATSTRESS_k4 config=latstress_1x arm=k4 K=4 jitter_cv=0.0 seed=2
t=0-3500 outcome=win survival=3500/3500 realized_gap=5.23 cv=0.85 dispatches=669 log_steps=524 deposits(bin)=149
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3500 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-3500 digest_version=1.1 est_tokens=9382 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=350 10% T=26 P=27 B=28 (OBS t=501) I=100.0
t=700 20% T=26 P=27 B=28 (OBS t=501) I=100.0
t=1050 30% T=26 P=19 B=29 (OBS t=1001) I=100.0
t=1400 40% T=25 P=24 B=23 (OBS t=1501) I=100.0
t=1750 50% T=25 P=24 B=23 (OBS t=1501) I=100.0
t=2100 60% T=23 P=20 B=26 (OBS t=2001) I=100.0
t=2450 70% T=16 P=14 B=21 (OBS t=2501) I=100.0
t=2800 80% T=6 P=6 B=15 (OBS t=3001) I=100.0
t=3150 90% T=6 P=6 B=15 (OBS t=3001) I=100.0
t=3500 100% T=1 P=0 B=10 (OBS t=3501) I=57.6
t=2821 power first <= 25% (controller critical= readout)
t=2977 thermal first <= 25% (controller critical= readout)
t=3085 power first <= 10% (controller critical= readout)
t=3213 thermal first <= 10% (controller critical= readout)
t=3349 power first <= 0% (controller critical= readout)
t=3457 thermal first <= 0% (controller critical= readout)
t=3342 integrity first < 100 (99.85)
t=3489 integrity floor 57.62
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=3-147 A0.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 52t in 5 spans
t=147-307 A0.C2 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 52t in 5 spans
t=307-443 A0.C3 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 52t in 5 spans
t=443-587 A0.C4 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 40t in 5 spans
t=587-731 A0.C5 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 44t in 5 spans
t=731-879 A0.C6 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 44t in 5 spans
t=879-943 A0.C7 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 15t in 2 spans
t=943-1059 A0.C8 Z0>Z3 8t | gather x3 Z3(P)x3 | >Z0 8t | process x3 | deposit x3 | idle 37t in 4 spans
t=1059-1127 A0.C9 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 19t in 2 spans
t=1127-1227 A0.C10 Z0>Z2 6t | gather x3 Z2(T)x3 | >Z0 6t | process x3 | deposit x3 | idle 25t in 4 spans
t=1227-1371 A0.C11 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 44t in 5 spans
t=1371-1507 A0.C12 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 40t in 5 spans
t=1507-1663 A0.C13 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 48t in 5 spans
t=1663-1807 A0.C14 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 48t in 5 spans
t=1807-1943 A0.C15 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 44t in 5 spans
t=1943-2015 A0.C16 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 19t in 2 spans
t=2015-2083 A0.C17 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2083-2151 A0.C18 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2151-2219 A0.C19 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2219-2287 A0.C20 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2287-2355 A0.C21 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2355-2423 A0.C22 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 19t in 2 spans
t=2423-2491 A0.C23 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2491-2559 A0.C24 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2559-2627 A0.C25 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2627-2695 A0.C26 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2695-2763 A0.C27 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 19t in 2 spans
t=2763-2831 A0.C28 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2831-2899 A0.C29 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2899-2967 A0.C30 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2967-3031 A0.C31 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 15t in 2 spans
t=3031-3099 A0.C32 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=3099-3167 A0.C33 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=3167-3235 A0.C34 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=3235-3303 A0.C35 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 19t in 2 spans
t=3303-3379 A0.C36 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 9t in 2 spans
t=3379-3487 A0.C37 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 9t in 2 spans
t=3487-3501 A0.C38 Z0>Z2 6t | gather x1 Z2(T)
t=0-3500 A0 SUMMARY cycles=38 gathers/trip={1: 25, 3: 2, 4: 11} zone_lanes={'T': 18, 'B/T': 16, 'P': 41} mean_cycle=92t idle=938t (26.8%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 75, 'noop': 37, 'process': 74, 'deposit': 74}
t=7-123 A1.C1 Z0>Z2 6t | gather x3 Z2(T)x3 | >Z0 6t | process x3 | deposit x3 | idle 37t in 4 spans
t=123-283 A1.C2 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 44t in 5 spans
t=283-419 A1.C3 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 44t in 5 spans
t=419-519 A1.C4 Z0>Z2 6t | gather x3 Z2(T)x3 | >Z0 6t | process x3 | deposit x3 | idle 25t in 4 spans
t=519-663 A1.C5 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 44t in 5 spans
t=663-827 A1.C6 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 40t in 5 spans
t=827-967 A1.C7 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 48t in 5 spans
t=967-1035 A1.C8 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=1035-1151 A1.C9 Z0>Z3 8t | gather x3 Z3(P)x3 | >Z0 8t | process x3 | deposit x3 | idle 37t in 4 spans
t=1151-1295 A1.C10 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 40t in 5 spans
t=1295-1435 A1.C11 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 40t in 5 spans
t=1435-1599 A1.C12 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 40t in 5 spans
t=1599-1743 A1.C13 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 44t in 5 spans
t=1743-1891 A1.C14 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 48t in 5 spans
t=1891-2023 A1.C15 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 40t in 5 spans
t=2023-2091 A1.C16 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2091-2159 A1.C17 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2159-2227 A1.C18 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2227-2295 A1.C19 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2295-2363 A1.C20 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 19t in 2 spans
t=2363-2431 A1.C21 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2431-2499 A1.C22 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2499-2567 A1.C23 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2567-2635 A1.C24 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2635-2703 A1.C25 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 19t in 2 spans
t=2703-2771 A1.C26 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2771-2839 A1.C27 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2839-2907 A1.C28 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2907-2975 A1.C29 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=2975-3039 A1.C30 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 15t in 2 spans
t=3039-3107 A1.C31 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=3107-3175 A1.C32 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=3175-3243 A1.C33 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 19t in 2 spans
t=3243-3311 A1.C34 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 15t in 2 spans
t=3311-3387 A1.C35 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 12t in 2 spans
t=3387-3495 A1.C36 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 12t in 2 spans
t=3495-3501 A1.C37 Z0>? ?t | ABORTED no gather
t=0-3500 A1 SUMMARY cycles=37 gathers/trip={0: 1, 1: 22, 3: 3, 4: 11} zone_lanes={'T': 19, 'B/T': 16, 'P': 40} mean_cycle=94t idle=912t (26.1%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 2, 'gather': 75, 'noop': 36, 'process': 75, 'deposit': 75}

## E. EVENT LOG
t=3342-3373 E.1 integrity 100.0->95.2 (declining)
t=3349 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=3414-3489 E.3 integrity 95.2->57.6 (declining)
t=3457 E.4 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=3501 E.5 end of metrics log outcome=win
t=3381-3500 TERMINAL SEGMENT (last 10 logged steps):
t=3381 A1 deposit critical=power(2%) energy=100
t=3389 A0 gather critical=thermal(2%) energy=86
t=3397 A1 gather critical=thermal(1%) energy=88
t=3457 A0 noop critical=thermal(0%) energy=91
t=3461 A0 process critical=thermal(0%) energy=91
t=3465 A1 noop critical=thermal(0%) energy=91
t=3469 A1 process critical=thermal(0%) energy=92
t=3481 A0 deposit critical=thermal(0%) energy=95
t=3489 A1 deposit critical=thermal(0%) energy=96
t=3497 A0 gather critical=power(1%) energy=85

## C. CONTROLLER TURN USE
t=0-350 log_steps=59 {'move_to': 2, 'gather': 23, 'noop': 4, 'process': 15, 'deposit': 15} bin_action_starts=50 | per-agent A0:31 A1:28
t=350-700 log_steps=66 {'noop': 6, 'process': 21, 'deposit': 21, 'gather': 18} bin_action_starts=48 | per-agent A0:31 A1:35
t=700-1050 log_steps=59 {'process': 19, 'gather': 15, 'deposit': 19, 'noop': 6} bin_action_starts=46 | per-agent A0:31 A1:28
t=1050-1400 log_steps=60 {'gather': 21, 'noop': 6, 'process': 17, 'deposit': 16} bin_action_starts=50 | per-agent A0:30 A1:30
t=1400-1750 log_steps=60 {'deposit': 19, 'gather': 17, 'process': 19, 'noop': 5} bin_action_starts=46 | per-agent A0:29 A1:31
t=1750-2100 log_steps=59 {'deposit': 19, 'gather': 16, 'process': 18, 'noop': 6} bin_action_starts=48 | per-agent A0:29 A1:30
t=2100-2450 log_steps=41 {'gather': 11, 'noop': 10, 'process': 10, 'deposit': 10} bin_action_starts=42 | per-agent A0:20 A1:21
t=2450-2800 log_steps=41 {'noop': 10, 'process': 10, 'deposit': 10, 'move_to': 1, 'gather': 10} bin_action_starts=40 | per-agent A0:20 A1:21
t=2800-3150 log_steps=42 {'noop': 11, 'process': 11, 'deposit': 10, 'gather': 10} bin_action_starts=40 | per-agent A0:22 A1:20
t=3150-3500 log_steps=37 {'noop': 9, 'process': 9, 'deposit': 10, 'gather': 9} bin_action_starts=36 | per-agent A0:18 A1:19
t=0-3500 critical-lane priority flips per 1000 ticks: 0:7 1000:6 2000:9 3000:5
t=0-3500 gathers in a zone not serving the critical lane at dispatch: 17/150

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(67%) energy=100
t=5 A1 move_to critical=thermal(66%) energy=100
t=13 A0 gather critical=thermal(66%) energy=88
t=17 A1 gather critical=thermal(65%) energy=88
t=21 A0 gather critical=thermal(65%) energy=88
t=25 A1 gather critical=thermal(65%) energy=88
t=29 A0 gather critical=thermal(64%) energy=87
t=33 A1 gather critical=thermal(64%) energy=87
t=37 A0 gather critical=thermal(64%) energy=86
t=69 A1 noop critical=thermal(61%) energy=92
t=73 A0 noop critical=thermal(61%) energy=91
t=77 A1 process critical=thermal(61%) energy=99
t=81 A0 process critical=thermal(60%) energy=98
t=85 A1 deposit critical=thermal(60%) energy=100
t=89 A1 process critical=biofilter(63%) energy=100
t=93 A0 deposit critical=biofilter(63%) energy=100
t=97 A0 process critical=biofilter(63%) energy=100
t=101 A1 deposit critical=biofilter(63%) energy=100
t=105 A1 process critical=biofilter(63%) energy=100
t=109 A0 deposit critical=biofilter(63%) energy=100
t=113 A0 process critical=biofilter(63%) energy=100
t=117 A1 deposit critical=biofilter(62%) energy=100
t=125 A0 deposit critical=biofilter(62%) energy=100
t=129 A0 process critical=biofilter(62%) energy=100
t=137 A0 deposit critical=biofilter(62%) energy=100
t=141 A1 gather critical=biofilter(61%) energy=81
t=149 A1 gather critical=biofilter(61%) energy=80
t=153 A1 gather critical=biofilter(61%) energy=80
t=157 A1 gather critical=biofilter(61%) energy=79
t=161 A0 gather critical=biofilter(61%) energy=81
t=169 A0 gather critical=biofilter(60%) energy=80
t=173 A0 gather critical=biofilter(60%) energy=80
t=177 A0 gather critical=power(60%) energy=79
t=217 A1 noop critical=power(55%) energy=92
t=221 A1 process critical=power(54%) energy=96
t=229 A1 deposit critical=power(53%) energy=100
t=233 A0 noop critical=power(53%) energy=92
t=237 A1 process critical=power(52%) energy=100
t=241 A0 process critical=power(52%) energy=99
t=245 A1 deposit critical=power(51%) energy=100
t=249 A1 process critical=power(51%) energy=100
t=253 A0 deposit critical=power(50%) energy=100
t=257 A0 process critical=power(50%) energy=100
t=261 A1 deposit critical=power(49%) energy=100
t=265 A1 process critical=power(49%) energy=100
t=269 A0 deposit critical=power(48%) energy=100
t=273 A0 process critical=power(48%) energy=100
t=277 A1 deposit critical=power(47%) energy=100
t=285 A0 deposit critical=power(46%) energy=100
t=289 A0 process critical=power(45%) energy=100
t=293 A1 gather critical=power(45%) energy=86
t=297 A0 deposit critical=power(44%) energy=100
t=301 A1 gather critical=power(44%) energy=86
t=309 A1 gather critical=power(43%) energy=86
t=313 A1 gather critical=power(42%) energy=85
t=317 A0 gather critical=power(42%) energy=86
t=325 A0 gather critical=power(41%) energy=86
t=329 A0 gather critical=power(40%) energy=86
t=333 A0 gather critical=power(40%) energy=85
t=353 A1 noop critical=power(37%) energy=90
t=357 A1 process critical=power(36%) energy=94
t=365 A1 deposit critical=power(35%) energy=100
t=369 A0 noop critical=power(45%) energy=90
t=373 A1 process critical=power(44%) energy=100
t=377 A0 process critical=power(44%) energy=97
t=381 A1 deposit critical=power(43%) energy=100
t=385 A1 process critical=power(53%) energy=100
t=389 A0 deposit critical=power(52%) energy=100
t=393 A0 process critical=power(62%) energy=100
t=397 A1 deposit critical=power(61%) energy=100
t=401 A1 process critical=power(71%) energy=100
t=405 A0 deposit critical=power(70%) energy=100
t=409 A0 process critical=power(80%) energy=100
t=413 A1 deposit critical=power(79%) energy=100
t=421 A0 deposit critical=thermal(86%) energy=100
t=425 A0 process critical=thermal(86%) energy=100
t=429 A1 gather critical=thermal(86%) energy=88
t=433 A0 deposit critical=thermal(85%) energy=100
t=437 A1 gather critical=thermal(85%) energy=88
t=445 A1 gather critical=thermal(84%) energy=87
t=457 A0 gather critical=thermal(83%) energy=81
t=461 A0 gather critical=thermal(83%) energy=80
t=465 A0 gather critical=thermal(83%) energy=79
t=469 A0 gather critical=thermal(82%) energy=79
t=477 A1 noop critical=thermal(82%) energy=92
t=481 A1 process critical=thermal(82%) energy=95
t=489 A1 deposit critical=thermal(81%) energy=100
t=493 A1 process critical=thermal(87%) energy=100
t=501 A1 deposit critical=thermal(87%) energy=100
t=505 A1 process critical=thermal(90%) energy=100
t=513 A1 deposit critical=thermal(89%) energy=100
t=525 A0 noop critical=power(88%) energy=92
t=529 A0 process critical=power(87%) energy=95
t=533 A1 gather critical=power(87%) energy=86
t=537 A0 deposit critical=power(86%) energy=100
t=541 A1 gather critical=power(86%) energy=86
t=545 A0 process critical=power(85%) energy=100
t=549 A1 gather critical=power(85%) energy=86
t=553 A0 deposit critical=power(84%) energy=100
t=557 A1 gather critical=power(84%) energy=85
t=561 A0 process critical=power(83%) energy=100
t=569 A0 deposit critical=power(82%) energy=100
t=573 A0 process critical=power(82%) energy=100
t=581 A0 deposit critical=power(81%) energy=100
t=597 A1 noop critical=power(78%) energy=90
t=601 A0 gather critical=power(78%) energy=86
t=605 A1 process critical=power(77%) energy=97
t=609 A0 gather critical=power(77%) energy=86
t=613 A1 deposit critical=power(76%) energy=100
t=617 A0 gather critical=power(86%) energy=86
t=621 A1 process critical=power(85%) energy=100
t=625 A0 gather critical=power(85%) energy=85
t=629 A1 deposit critical=power(84%) energy=100
t=637 A1 process critical=biofilter(87%) energy=100
t=645 A1 deposit critical=biofilter(87%) energy=100
t=649 A1 process critical=biofilter(87%) energy=100
t=657 A1 deposit critical=biofilter(86%) energy=100
t=665 A0 noop critical=biofilter(86%) energy=90
t=669 A0 process critical=biofilter(86%) energy=94
t=677 A0 deposit critical=biofilter(86%) energy=100
t=681 A1 gather critical=biofilter(85%) energy=81
t=685 A0 process critical=biofilter(85%) energy=100
t=689 A1 gather critical=biofilter(85%) energy=80
t=693 A0 deposit critical=biofilter(85%) energy=100
t=697 A1 gather critical=biofilter(85%) energy=80
t=701 A0 process critical=biofilter(85%) energy=100
t=705 A1 gather critical=biofilter(85%) energy=79
t=709 A0 deposit critical=biofilter(84%) energy=100
t=717 A0 process critical=biofilter(84%) energy=100
t=725 A0 deposit critical=biofilter(84%) energy=100
t=745 A0 gather critical=biofilter(83%) energy=81
t=749 A0 gather critical=biofilter(83%) energy=80
t=753 A0 gather critical=biofilter(83%) energy=80
t=757 A0 gather critical=biofilter(83%) energy=79
t=765 A1 noop critical=biofilter(82%) energy=92
t=769 A1 process critical=biofilter(82%) energy=96
t=777 A1 deposit critical=biofilter(82%) energy=100
t=781 A1 process critical=thermal(84%) energy=100
t=789 A1 deposit critical=thermal(83%) energy=100
t=793 A1 process critical=thermal(83%) energy=100
t=801 A1 deposit critical=thermal(82%) energy=100
t=805 A1 process critical=thermal(82%) energy=100
t=813 A0 noop critical=thermal(81%) energy=92
t=817 A1 deposit critical=thermal(81%) energy=100
t=821 A0 process critical=thermal(81%) energy=99
t=829 A0 deposit critical=thermal(80%) energy=100
t=833 A0 process critical=thermal(80%) energy=100
t=837 A1 gather critical=thermal(80%) energy=88
t=841 A0 deposit critical=thermal(79%) energy=100
t=845 A1 gather critical=thermal(79%) energy=88
t=849 A0 process critical=thermal(79%) energy=100
t=853 A1 gather critical=thermal(78%) energy=87
t=857 A0 deposit critical=thermal(78%) energy=100
t=861 A1 gather critical=thermal(78%) energy=86
t=865 A0 process critical=thermal(77%) energy=100
t=873 A0 deposit critical=thermal(77%) energy=100
t=889 A0 gather critical=thermal(75%) energy=88
t=897 A1 noop critical=thermal(75%) energy=91
t=901 A1 process critical=thermal(74%) energy=94
t=909 A1 deposit critical=thermal(74%) energy=100
t=913 A1 process critical=power(75%) energy=100
t=921 A0 noop critical=power(74%) energy=93
t=925 A1 deposit critical=power(74%) energy=100
t=929 A0 process critical=power(73%) energy=100
t=933 A1 process critical=power(73%) energy=100
t=937 A0 deposit critical=power(72%) energy=100
t=945 A1 deposit critical=power(71%) energy=100
t=949 A1 process critical=power(71%) energy=100
t=953 A0 gather critical=power(70%) energy=86
t=957 A1 deposit critical=power(70%) energy=100
t=961 A0 gather critical=power(69%) energy=86
t=969 A0 gather critical=power(68%) energy=86
t=977 A1 gather critical=power(67%) energy=86
t=1005 A0 noop critical=power(63%) energy=91
t=1009 A0 process critical=power(63%) energy=94
t=1013 A1 noop critical=power(62%) energy=91
t=1017 A1 process critical=power(62%) energy=95
t=1021 A0 deposit critical=power(61%) energy=100
t=1025 A0 process critical=power(71%) energy=100
t=1029 A1 deposit critical=power(70%) energy=100
t=1037 A0 deposit critical=power(72%) energy=100
t=1041 A0 process critical=power(82%) energy=100
t=1045 A1 gather critical=power(81%) energy=86
t=1049 A0 deposit critical=power(81%) energy=100
t=1053 A1 gather critical=thermal(82%) energy=86
t=1061 A1 gather critical=thermal(82%) energy=86
t=1069 A0 gather critical=thermal(81%) energy=88
t=1097 A1 noop critical=thermal(79%) energy=91
t=1101 A0 noop critical=thermal(78%) energy=93
t=1105 A1 process critical=thermal(78%) energy=98
t=1109 A0 process critical=thermal(78%) energy=100
t=1113 A1 deposit critical=thermal(77%) energy=100
t=1117 A1 process critical=thermal(77%) energy=100
t=1121 A0 deposit critical=thermal(77%) energy=100
t=1129 A1 deposit critical=thermal(79%) energy=100
t=1133 A1 process critical=thermal(79%) energy=100
t=1137 A0 gather critical=thermal(79%) energy=88
t=1141 A1 deposit critical=thermal(79%) energy=100
t=1145 A0 gather critical=thermal(78%) energy=88
t=1153 A0 gather critical=thermal(78%) energy=87
t=1165 A1 gather critical=thermal(77%) energy=81
t=1169 A1 gather critical=thermal(76%) energy=80
t=1173 A1 gather critical=thermal(76%) energy=79
t=1177 A1 gather critical=thermal(76%) energy=79
t=1185 A0 noop critical=thermal(75%) energy=92
t=1189 A0 process critical=thermal(75%) energy=95
t=1197 A0 deposit critical=thermal(74%) energy=100
t=1201 A0 process critical=thermal(77%) energy=100
t=1209 A0 deposit critical=thermal(76%) energy=100
t=1213 A0 process critical=power(79%) energy=100
t=1221 A0 deposit critical=power(78%) energy=100
t=1233 A1 noop critical=power(77%) energy=92
t=1237 A1 process critical=power(76%) energy=95
t=1241 A0 gather critical=power(76%) energy=86
t=1245 A1 deposit critical=power(75%) energy=100
t=1249 A0 gather critical=power(75%) energy=86
t=1253 A1 process critical=power(74%) energy=100
t=1257 A0 gather critical=power(74%) energy=86
t=1261 A1 deposit critical=power(73%) energy=100
t=1265 A0 gather critical=power(72%) energy=85
t=1269 A1 process critical=power(72%) energy=100
t=1277 A1 deposit critical=power(71%) energy=100
t=1281 A1 process critical=power(70%) energy=100
t=1289 A1 deposit critical=power(69%) energy=100
t=1305 A0 noop critical=power(67%) energy=90
t=1309 A1 gather critical=power(67%) energy=86
t=1313 A0 process critical=power(66%) energy=97
t=1317 A1 gather critical=power(66%) energy=86
t=1321 A0 deposit critical=power(65%) energy=100
t=1325 A1 gather critical=power(71%) energy=86
t=1329 A0 process critical=power(71%) energy=100
t=1333 A1 gather critical=power(70%) energy=85
t=1337 A0 deposit critical=power(70%) energy=100
t=1345 A0 process critical=power(72%) energy=100
t=1353 A0 deposit critical=power(71%) energy=100
t=1357 A0 process critical=power(74%) energy=100
t=1365 A0 deposit critical=power(73%) energy=100
t=1373 A1 noop critical=power(75%) energy=90
t=1377 A1 process critical=power(74%) energy=94
t=1381 A0 gather critical=power(74%) energy=86
t=1385 A1 deposit critical=power(73%) energy=100
t=1389 A0 gather critical=power(76%) energy=86
t=1393 A1 process critical=power(76%) energy=100
t=1397 A0 gather critical=power(75%) energy=86
t=1401 A1 deposit critical=power(75%) energy=100
t=1405 A0 gather critical=power(77%) energy=85
t=1409 A1 process critical=power(77%) energy=100
t=1417 A1 deposit critical=power(76%) energy=100
t=1421 A1 process critical=power(79%) energy=100
t=1429 A1 deposit critical=power(78%) energy=100
t=1445 A0 noop critical=power(79%) energy=90
t=1449 A0 process critical=power(78%) energy=94
t=1453 A1 gather critical=power(78%) energy=81
t=1457 A0 deposit critical=power(77%) energy=100
t=1461 A1 gather critical=biofilter(78%) energy=80
t=1465 A0 process critical=biofilter(78%) energy=100
t=1469 A1 gather critical=biofilter(78%) energy=79
t=1473 A0 deposit critical=biofilter(78%) energy=100
t=1477 A1 gather critical=biofilter(78%) energy=79
t=1481 A0 process critical=biofilter(78%) energy=100
t=1489 A0 deposit critical=biofilter(77%) energy=100
t=1493 A0 process critical=biofilter(77%) energy=100
t=1501 A0 deposit critical=biofilter(77%) energy=100
t=1521 A0 gather critical=biofilter(76%) energy=81
t=1525 A0 gather critical=biofilter(76%) energy=80
t=1529 A0 gather critical=biofilter(76%) energy=80
t=1533 A0 gather critical=biofilter(76%) energy=79
t=1537 A1 noop critical=biofilter(76%) energy=92
t=1545 A1 process critical=biofilter(75%) energy=99
t=1553 A1 deposit critical=biofilter(75%) energy=100
t=1557 A1 process critical=power(78%) energy=100
t=1565 A1 deposit critical=power(76%) energy=100
t=1569 A1 process critical=power(76%) energy=100
t=1577 A1 deposit critical=power(75%) energy=100
t=1581 A1 process critical=power(74%) energy=100
t=1589 A1 deposit critical=power(73%) energy=100
t=1593 A0 noop critical=power(73%) energy=92
t=1601 A0 process critical=power(72%) energy=99
t=1609 A0 deposit critical=power(71%) energy=100
t=1613 A1 gather critical=power(70%) energy=86
t=1617 A0 process critical=power(70%) energy=100
t=1621 A1 gather critical=power(69%) energy=86
t=1625 A0 deposit critical=power(69%) energy=100
t=1629 A1 gather critical=power(68%) energy=86
t=1633 A0 process critical=power(68%) energy=100
t=1637 A1 gather critical=power(67%) energy=85
t=1641 A0 deposit critical=power(66%) energy=100
t=1649 A0 process critical=power(65%) energy=100
t=1657 A0 deposit critical=power(64%) energy=100
t=1673 A0 gather critical=power(62%) energy=86
t=1677 A1 noop critical=power(62%) energy=90
t=1681 A0 gather critical=power(61%) energy=86
t=1685 A1 process critical=power(61%) energy=97
t=1689 A0 gather critical=power(60%) energy=86
t=1693 A1 deposit critical=power(60%) energy=100
t=1697 A0 gather critical=power(69%) energy=85
t=1701 A1 process critical=power(69%) energy=100
t=1709 A1 deposit critical=power(68%) energy=100
t=1713 A1 process critical=power(70%) energy=100
t=1721 A1 deposit critical=power(69%) energy=100
t=1725 A1 process critical=power(72%) energy=100
t=1733 A1 deposit critical=power(71%) energy=100
t=1737 A0 noop critical=power(74%) energy=90
t=1745 A0 process critical=power(73%) energy=97
t=1753 A0 deposit critical=power(72%) energy=100
t=1757 A1 gather critical=thermal(73%) energy=86
t=1761 A0 process critical=thermal(72%) energy=100
t=1765 A1 gather critical=thermal(72%) energy=86
t=1769 A0 deposit critical=thermal(72%) energy=100
t=1773 A1 gather critical=thermal(71%) energy=86
t=1777 A0 process critical=thermal(71%) energy=100
t=1781 A1 gather critical=thermal(71%) energy=85
t=1785 A0 deposit critical=thermal(70%) energy=100
t=1793 A0 process critical=thermal(70%) energy=100
t=1801 A0 deposit critical=thermal(69%) energy=100
t=1817 A0 gather critical=thermal(68%) energy=88
t=1821 A1 noop critical=thermal(67%) energy=90
t=1825 A0 gather critical=thermal(67%) energy=88
t=1829 A1 process critical=thermal(67%) energy=97
t=1833 A0 gather critical=thermal(66%) energy=87
t=1837 A1 deposit critical=thermal(66%) energy=100
t=1841 A0 gather critical=thermal(66%) energy=86
t=1845 A1 process critical=thermal(66%) energy=100
t=1853 A1 deposit critical=thermal(65%) energy=100
t=1857 A1 process critical=thermal(65%) energy=100
t=1865 A1 deposit critical=thermal(64%) energy=100
t=1869 A1 process critical=thermal(64%) energy=100
t=1877 A0 noop critical=thermal(63%) energy=91
t=1881 A1 deposit critical=thermal(63%) energy=100
t=1885 A0 process critical=thermal(62%) energy=98
t=1893 A0 deposit critical=thermal(62%) energy=100
t=1897 A0 process critical=thermal(68%) energy=100
t=1901 A1 gather critical=thermal(68%) energy=88
t=1905 A0 deposit critical=thermal(67%) energy=100
t=1909 A1 gather critical=thermal(70%) energy=88
t=1913 A0 process critical=thermal(70%) energy=100
t=1917 A1 gather critical=thermal(70%) energy=87
t=1921 A0 deposit critical=thermal(69%) energy=100
t=1925 A1 gather critical=thermal(72%) energy=86
t=1929 A0 process critical=thermal(72%) energy=100
t=1937 A0 deposit critical=thermal(71%) energy=100
t=1953 A0 gather critical=power(72%) energy=86
t=1961 A1 noop critical=power(71%) energy=91
t=1965 A1 process critical=power(71%) energy=94
t=1973 A1 deposit critical=power(70%) energy=100
t=1977 A1 process critical=power(69%) energy=100
t=1985 A1 deposit critical=power(68%) energy=100
t=1989 A0 noop critical=power(67%) energy=91
t=1993 A1 process critical=power(67%) energy=100
t=1997 A0 process critical=power(66%) energy=98
t=2001 A1 deposit critical=power(66%) energy=100
t=2005 A1 process critical=power(65%) energy=100
t=2009 A0 deposit critical=power(65%) energy=100
t=2017 A1 deposit critical=power(70%) energy=100
t=2025 A0 gather critical=power(69%) energy=86
t=2033 A1 gather critical=power(68%) energy=86
t=2061 A0 noop critical=power(65%) energy=91
t=2065 A0 process critical=power(64%) energy=95
t=2069 A1 noop critical=power(64%) energy=91
t=2073 A1 process critical=power(63%) energy=95
t=2077 A0 deposit critical=power(63%) energy=100
t=2085 A1 deposit critical=power(65%) energy=100
t=2093 A0 gather critical=power(67%) energy=86
t=2101 A1 gather critical=power(66%) energy=86
t=2129 A0 noop critical=power(62%) energy=91
t=2133 A0 process critical=power(62%) energy=95
t=2137 A1 noop critical=power(61%) energy=91
t=2141 A1 process critical=power(61%) energy=95
t=2145 A0 deposit critical=power(60%) energy=100
t=2153 A1 deposit critical=power(63%) energy=100
t=2161 A0 gather critical=power(65%) energy=86
t=2169 A1 gather critical=power(64%) energy=86
t=2197 A0 noop critical=power(60%) energy=91
t=2201 A0 process critical=power(60%) energy=95
t=2205 A1 noop critical=power(59%) energy=91
t=2209 A1 process critical=power(59%) energy=95
t=2213 A0 deposit critical=power(58%) energy=100
t=2221 A1 deposit critical=power(60%) energy=100
t=2229 A0 gather critical=power(63%) energy=86
t=2237 A1 gather critical=power(62%) energy=86
t=2265 A0 noop critical=power(58%) energy=91
t=2269 A0 process critical=power(57%) energy=95
t=2273 A1 noop critical=power(57%) energy=91
t=2277 A1 process critical=power(56%) energy=95
t=2281 A0 deposit critical=power(56%) energy=100
t=2289 A1 deposit critical=power(58%) energy=100
t=2297 A0 gather critical=thermal(59%) energy=86
t=2305 A1 gather critical=thermal(59%) energy=88
t=2333 A0 noop critical=power(56%) energy=91
t=2337 A1 noop critical=power(55%) energy=93
t=2341 A0 process critical=power(55%) energy=98
t=2345 A1 process critical=power(54%) energy=100
t=2349 A0 deposit critical=power(54%) energy=100
t=2357 A1 deposit critical=thermal(55%) energy=100
t=2365 A0 gather critical=power(55%) energy=88
t=2373 A1 gather critical=power(54%) energy=86
t=2397 A0 noop critical=power(51%) energy=93
t=2401 A0 process critical=power(50%) energy=97
t=2409 A1 noop critical=power(49%) energy=91
t=2413 A0 deposit critical=power(49%) energy=100
t=2417 A1 process critical=power(48%) energy=98
t=2425 A1 deposit critical=power(47%) energy=100
t=2433 A0 gather critical=power(49%) energy=86
t=2441 A1 gather critical=power(48%) energy=86
t=2469 A0 noop critical=power(45%) energy=91
t=2473 A0 process critical=power(44%) energy=95
t=2477 A1 noop critical=power(43%) energy=91
t=2481 A1 process critical=power(43%) energy=95
t=2485 A0 deposit critical=power(42%) energy=100
t=2493 A1 deposit critical=power(45%) energy=100
t=2497 A1 move_to critical=power(48%) energy=100
t=2501 A0 gather critical=power(47%) energy=86
t=2509 A1 gather critical=power(46%) energy=86
t=2537 A0 noop critical=power(42%) energy=91
t=2541 A0 process critical=power(42%) energy=95
t=2545 A1 noop critical=power(41%) energy=91
t=2549 A1 process critical=power(41%) energy=95
t=2553 A0 deposit critical=power(40%) energy=100
t=2561 A1 deposit critical=power(42%) energy=100
t=2569 A0 gather critical=power(45%) energy=86
t=2577 A1 gather critical=power(44%) energy=86
t=2605 A0 noop critical=power(40%) energy=91
t=2609 A0 process critical=power(39%) energy=95
t=2613 A1 noop critical=power(39%) energy=91
t=2617 A1 process critical=power(38%) energy=95
t=2621 A0 deposit critical=power(38%) energy=100
t=2629 A1 deposit critical=power(40%) energy=100
t=2637 A0 gather critical=thermal(42%) energy=86
t=2645 A1 gather critical=power(41%) energy=88
t=2673 A0 noop critical=power(38%) energy=91
t=2677 A1 noop critical=power(37%) energy=93
t=2681 A0 process critical=power(37%) energy=98
t=2685 A1 process critical=power(36%) energy=100
t=2689 A0 deposit critical=power(36%) energy=100
t=2697 A1 deposit critical=thermal(37%) energy=100
t=2705 A0 gather critical=power(37%) energy=88
t=2713 A1 gather critical=power(36%) energy=86
t=2737 A0 noop critical=power(33%) energy=93
t=2741 A0 process critical=power(32%) energy=97
t=2749 A1 noop critical=power(31%) energy=91
t=2753 A0 deposit critical=power(31%) energy=100
t=2757 A1 process critical=power(30%) energy=98
t=2765 A1 deposit critical=power(29%) energy=100
t=2773 A0 gather critical=power(31%) energy=86
t=2781 A1 gather critical=power(30%) energy=86
t=2809 A0 noop critical=power(27%) energy=91
t=2813 A0 process critical=power(26%) energy=95
t=2817 A1 noop critical=power(26%) energy=91
t=2821 A1 process critical=power(25%) energy=95
t=2825 A0 deposit critical=power(24%) energy=100
t=2833 A1 deposit critical=power(27%) energy=100
t=2841 A0 gather critical=power(29%) energy=86
t=2849 A1 gather critical=power(28%) energy=86
t=2877 A0 noop critical=power(24%) energy=91
t=2881 A0 process critical=power(24%) energy=95
t=2885 A1 noop critical=power(23%) energy=91
t=2889 A1 process critical=power(23%) energy=95
t=2893 A0 deposit critical=power(22%) energy=100
t=2901 A1 deposit critical=power(25%) energy=100
t=2909 A0 gather critical=power(27%) energy=86
t=2917 A1 gather critical=power(26%) energy=86
t=2945 A0 noop critical=power(22%) energy=91
t=2949 A0 process critical=power(22%) energy=95
t=2953 A1 noop critical=power(21%) energy=91
t=2957 A1 process critical=power(20%) energy=95
t=2961 A0 deposit critical=power(20%) energy=100
t=2969 A1 deposit critical=power(22%) energy=100
t=2977 A0 gather critical=thermal(22%) energy=88
t=2985 A1 gather critical=thermal(21%) energy=88
t=3009 A0 noop critical=thermal(19%) energy=93
t=3013 A0 process critical=thermal(19%) energy=97
t=3017 A1 noop critical=thermal(18%) energy=93
t=3021 A1 process critical=thermal(18%) energy=97
t=3025 A0 deposit critical=thermal(18%) energy=100
t=3033 A1 deposit critical=power(17%) energy=100
t=3041 A0 gather critical=power(16%) energy=86
t=3049 A1 gather critical=power(15%) energy=86
t=3077 A0 noop critical=power(11%) energy=91
t=3081 A0 process critical=power(11%) energy=95
t=3085 A1 noop critical=power(10%) energy=91
t=3089 A1 process critical=power(10%) energy=95
t=3093 A0 deposit critical=power(9%) energy=100
t=3101 A1 deposit critical=power(15%) energy=100
t=3109 A0 gather critical=power(17%) energy=86
t=3117 A1 gather critical=power(16%) energy=86
t=3145 A0 noop critical=power(12%) energy=91
t=3149 A0 process critical=power(12%) energy=95
t=3153 A1 noop critical=power(11%) energy=91
t=3157 A1 process critical=power(11%) energy=95
t=3161 A0 deposit critical=power(10%) energy=100
t=3169 A1 deposit critical=power(13%) energy=100
t=3177 A0 gather critical=thermal(12%) energy=86
t=3185 A1 gather critical=thermal(12%) energy=88
t=3213 A0 noop critical=thermal(9%) energy=91
t=3217 A1 noop critical=thermal(9%) energy=93
t=3221 A0 process critical=thermal(9%) energy=98
t=3225 A1 process critical=thermal(8%) energy=100
t=3229 A0 deposit critical=thermal(8%) energy=100
t=3237 A1 deposit critical=thermal(7%) energy=100
t=3245 A0 gather critical=power(9%) energy=88
t=3253 A1 gather critical=power(8%) energy=86
t=3277 A0 noop critical=power(5%) energy=93
t=3281 A0 process critical=power(5%) energy=97
t=3289 A1 noop critical=power(4%) energy=91
t=3293 A0 deposit critical=power(3%) energy=100
t=3297 A1 process critical=power(3%) energy=98
t=3305 A1 deposit critical=power(2%) energy=100
t=3313 A0 gather critical=power(4%) energy=86
t=3321 A1 gather critical=power(3%) energy=86
t=3349 A0 noop critical=power(0%) energy=91
t=3353 A0 process critical=power(0%) energy=95
t=3357 A1 noop critical=power(0%) energy=91
t=3361 A1 process critical=power(0%) energy=95
t=3373 A0 deposit critical=power(0%) energy=100
t=3381 A1 deposit critical=power(2%) energy=100
t=3389 A0 gather critical=thermal(2%) energy=86
t=3397 A1 gather critical=thermal(1%) energy=88
t=3457 A0 noop critical=thermal(0%) energy=91
t=3461 A0 process critical=thermal(0%) energy=91
t=3465 A1 noop critical=thermal(0%) energy=91
t=3469 A1 process critical=thermal(0%) energy=92
t=3481 A0 deposit critical=thermal(0%) energy=95
t=3489 A1 deposit critical=thermal(0%) energy=96
t=3497 A0 gather critical=power(1%) energy=85
