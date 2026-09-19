## H. HEADER
t=0-3500 unit_id=behavior-heuristic-ref-v1/heuristic_LATSTRESS_k1/s2_a1 controller=heuristic condition=heuristic_LATSTRESS_k1 config=latstress_1x arm=k1 K=None jitter_cv=0.0 seed=2
t=0-3500 outcome=win survival=3500/3500 realized_gap=? cv=? dispatches=0 log_steps=559 deposits(bin)=148
t=0-3500 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-3500 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-3500 digest_version=1.1 est_tokens=10580 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=350 10% T=24 P=30 B=27 (OBS t=500) I=100.0
t=700 20% T=24 P=30 B=27 (OBS t=500) I=100.0
t=1050 30% T=23 P=21 B=29 (OBS t=1000) I=100.0
t=1400 40% T=18 P=15 B=23 (OBS t=1500) I=100.0
t=1750 50% T=18 P=15 B=23 (OBS t=1500) I=100.0
t=2100 60% T=13 P=12 B=18 (OBS t=2000) I=100.0
t=2450 70% T=8 P=5 B=12 (OBS t=2500) I=100.0
t=2800 80% T=4 P=1 B=7 (OBS t=3000) I=100.0
t=3150 90% T=4 P=1 B=7 (OBS t=3000) I=95.2
t=3500 100% T=1 P=0 B=1 (OBS t=3500) I=7.6
t=2325 power first <= 25% (controller critical= readout)
t=2559 thermal first <= 25% (controller critical= readout)
t=2767 power first <= 10% (controller critical= readout)
t=2875 thermal first <= 10% (controller critical= readout)
t=3042 power first <= 0% (controller critical= readout)
t=3273 thermal first <= 0% (controller critical= readout)
t=3032 integrity first < 100 (99.85)
t=3500 integrity floor 7.56
t=3500 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=3-90 A0.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 12t in 4 spans
t=90-206 A0.C2 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 12t in 4 spans
t=206-300 A0.C3 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 12t in 4 spans
t=300-349 A0.C4 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=349-399 A0.C5 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=399-494 A0.C6 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 12t in 4 spans
t=494-543 A0.C7 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=543-593 A0.C8 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=593-711 A0.C9 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 12t in 4 spans
t=711-780 A0.C10 Z0>Z3 8t | gather x2 Z3(P)x2 | >Z0 8t | process x2 | deposit x2 | idle 6t in 2 spans
t=780-896 A0.C11 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 12t in 4 spans
t=896-953 A0.C12 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=953-1011 A0.C13 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1011-1070 A0.C14 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1070-1120 A0.C15 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1120-1178 A0.C16 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1178-1236 A0.C17 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1236-1286 A0.C18 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1286-1345 A0.C19 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1345-1403 A0.C20 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1403-1453 A0.C21 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1453-1511 A0.C22 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1511-1561 A0.C23 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1561-1620 A0.C24 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1620-1678 A0.C25 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1678-1728 A0.C26 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1728-1787 A0.C27 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1787-1845 A0.C28 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1845-1895 A0.C29 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1895-1953 A0.C30 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1953-2003 A0.C31 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2003-2062 A0.C32 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2062-2120 A0.C33 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2120-2170 A0.C34 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2170-2228 A0.C35 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2228-2278 A0.C36 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2278-2337 A0.C37 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2337-2395 A0.C38 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2395-2445 A0.C39 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2445-2504 A0.C40 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2504-2562 A0.C41 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2562-2612 A0.C42 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2612-2670 A0.C43 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2670-2720 A0.C44 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2720-2779 A0.C45 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2779-2837 A0.C46 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2837-2887 A0.C47 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2887-2945 A0.C48 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2945-2995 A0.C49 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2995-3066 A0.C50 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1
t=3066-3121 A0.C51 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1
t=3121-3191 A0.C52 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1
t=3191-3300 A0.C53 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1
t=3300-3374 A0.C54 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 4t in 1 spans
t=3374-3484 A0.C55 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1
t=3484-3500 A0.C56 Z0>Z3 8t | gather x1 Z3(P)
t=0-3500 A0 SUMMARY cycles=56 gathers/trip={1: 49, 2: 1, 4: 6} zone_lanes={'T': 24, 'B/T': 12, 'P': 39} mean_cycle=62t idle=208t (5.9%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 1, 'gather': 75, 'noop': 55, 'process': 74, 'deposit': 74}
t=4-91 A1.C1 Z0>Z2 6t | gather x4 Z2(T)x4 | >Z0 6t | process x4 | deposit x4 | idle 12t in 4 spans
t=91-207 A1.C2 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 12t in 4 spans
t=207-301 A1.C3 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 12t in 4 spans
t=301-350 A1.C4 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=350-400 A1.C5 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=400-495 A1.C6 Z0>Z3 8t | gather x4 Z3(P)x4 | >Z0 8t | process x4 | deposit x4 | idle 12t in 4 spans
t=495-544 A1.C7 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=544-594 A1.C8 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=594-712 A1.C9 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 12t in 4 spans
t=712-781 A1.C10 Z0>Z3 8t | gather x2 Z3(P)x2 | >Z0 8t | process x2 | deposit x2 | idle 6t in 2 spans
t=781-897 A1.C11 Z0>Z1 12t | gather x4 Z1(B/T)x4 | >Z0 7t | process x4 | deposit x4 | idle 12t in 4 spans
t=897-954 A1.C12 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=954-1012 A1.C13 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1012-1071 A1.C14 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1071-1121 A1.C15 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1121-1179 A1.C16 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1179-1237 A1.C17 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1237-1287 A1.C18 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1287-1346 A1.C19 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1346-1404 A1.C20 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1404-1454 A1.C21 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1454-1512 A1.C22 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1512-1562 A1.C23 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1562-1621 A1.C24 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1621-1679 A1.C25 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1679-1729 A1.C26 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1729-1788 A1.C27 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1788-1846 A1.C28 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1846-1896 A1.C29 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=1896-1954 A1.C30 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=1954-2004 A1.C31 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2004-2063 A1.C32 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2063-2121 A1.C33 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2121-2171 A1.C34 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2171-2229 A1.C35 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2229-2279 A1.C36 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2279-2338 A1.C37 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2338-2396 A1.C38 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2396-2446 A1.C39 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2446-2505 A1.C40 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2505-2563 A1.C41 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2563-2613 A1.C42 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2613-2671 A1.C43 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2671-2721 A1.C44 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2721-2780 A1.C45 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2780-2838 A1.C46 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2838-2888 A1.C47 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2888-2946 A1.C48 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=2946-2996 A1.C49 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1 | idle 3t in 1 spans
t=2996-3068 A1.C50 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1
t=3068-3116 A1.C51 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1
t=3116-3188 A1.C52 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1
t=3188-3296 A1.C53 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1
t=3296-3373 A1.C54 Z0>Z3 8t | gather x1 Z3(P) | >Z0 8t | process x1 | deposit x1 | idle 3t in 1 spans
t=3373-3482 A1.C55 Z0>Z2 6t | gather x1 Z2(T) | >Z0 6t | process x1 | deposit x1
t=3482-3500 A1.C56 Z0>Z3 8t | gather x1 Z3(P) | >Z0 ?t
t=0-3500 A1 SUMMARY cycles=56 gathers/trip={1: 49, 2: 1, 4: 6} zone_lanes={'T': 25, 'B/T': 12, 'P': 38} mean_cycle=62t idle=207t (5.9%; noop-at-Z0 runs >= 3t of loop 50t) log_steps={'move_to': 2, 'gather': 75, 'noop': 55, 'process': 74, 'deposit': 74}

## E. EVENT LOG
t=3032-3063 E.1 integrity 100.0->95.2 (declining)
t=3042 E.2 power at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=3165-3185 E.3 integrity 95.2->92.0 (declining)
t=3208-3369 E.4 integrity 92.0->41.6 (declining)
t=3273 E.5 thermal at 0% (offline) per controller critical= readout | agents: A0 Z0 move, A1 Z0 move
t=3377-3500 E.6 integrity 41.6->7.6 (declining, until end)
t=3500 E.7 end of metrics log outcome=win
t=3381-3500 TERMINAL SEGMENT (last 10 logged steps):
t=3381 A1 gather critical=thermal(0%) energy=88
t=3382 A0 gather critical=thermal(0%) energy=88
t=3458 A1 noop critical=thermal(0%) energy=90
t=3459 A0 noop critical=thermal(0%) energy=90
t=3460 A1 process critical=thermal(0%) energy=91
t=3461 A0 process critical=thermal(0%) energy=91
t=3479 A1 deposit critical=thermal(0%) energy=94
t=3481 A0 deposit critical=power(0%) energy=96
t=3492 A1 gather critical=power(0%) energy=81
t=3494 A0 gather critical=power(0%) energy=83

## C. CONTROLLER TURN USE
t=0-350 log_steps=88 {'move_to': 2, 'gather': 26, 'noop': 8, 'process': 26, 'deposit': 26} bin_action_starts=70 | per-agent A0:44 A1:44
t=350-700 log_steps=71 {'gather': 22, 'noop': 10, 'process': 20, 'deposit': 19} bin_action_starts=60 | per-agent A0:36 A1:35
t=700-1050 log_steps=63 {'deposit': 19, 'process': 18, 'gather': 18, 'noop': 8} bin_action_starts=56 | per-agent A0:31 A1:32
t=1050-1400 log_steps=53 {'noop': 14, 'process': 14, 'deposit': 13, 'gather': 12} bin_action_starts=50 | per-agent A0:27 A1:26
t=1400-1750 log_steps=51 {'deposit': 13, 'gather': 14, 'noop': 12, 'process': 12} bin_action_starts=54 | per-agent A0:25 A1:26
t=1750-2100 log_steps=49 {'noop': 12, 'process': 12, 'deposit': 12, 'gather': 12, 'move_to': 1} bin_action_starts=48 | per-agent A0:24 A1:25
t=2100-2450 log_steps=54 {'noop': 14, 'process': 14, 'deposit': 14, 'gather': 12} bin_action_starts=52 | per-agent A0:27 A1:27
t=2450-2800 log_steps=50 {'gather': 14, 'noop': 12, 'process': 12, 'deposit': 12} bin_action_starts=52 | per-agent A0:25 A1:25
t=2800-3150 log_steps=48 {'noop': 12, 'process': 12, 'deposit': 12, 'gather': 12} bin_action_starts=48 | per-agent A0:24 A1:24
t=3150-3500 log_steps=32 {'noop': 8, 'process': 8, 'deposit': 8, 'gather': 8} bin_action_starts=32 | per-agent A0:16 A1:16
t=0-3500 critical-lane priority flips per 1000 ticks: 0:8 1000:14 2000:10 3000:6
t=0-3500 gathers in a zone not serving the critical lane at dispatch: 14/150

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=1 A0 move_to critical=thermal(67%) energy=100
t=2 A1 move_to critical=thermal(67%) energy=100
t=11 A0 gather critical=thermal(66%) energy=88
t=12 A1 gather critical=thermal(66%) energy=88
t=15 A0 gather critical=thermal(65%) energy=88
t=16 A1 gather critical=thermal(65%) energy=88
t=19 A0 gather critical=thermal(65%) energy=87
t=20 A1 gather critical=thermal(65%) energy=87
t=23 A0 gather critical=thermal(65%) energy=86
t=24 A1 gather critical=thermal(65%) energy=86
t=54 A0 noop critical=thermal(62%) energy=90
t=55 A1 noop critical=thermal(62%) energy=90
t=56 A0 process critical=thermal(62%) energy=92
t=57 A1 process critical=thermal(62%) energy=92
t=62 A0 deposit critical=thermal(62%) energy=97
t=63 A1 deposit critical=biofilter(64%) energy=97
t=64 A0 process critical=biofilter(64%) energy=98
t=65 A1 process critical=biofilter(64%) energy=98
t=70 A0 deposit critical=biofilter(64%) energy=100
t=71 A1 deposit critical=biofilter(64%) energy=100
t=72 A0 process critical=biofilter(64%) energy=100
t=73 A1 process critical=biofilter(64%) energy=100
t=78 A0 deposit critical=biofilter(64%) energy=100
t=79 A1 deposit critical=biofilter(64%) energy=100
t=80 A0 process critical=biofilter(64%) energy=100
t=81 A1 process critical=biofilter(64%) energy=100
t=86 A0 deposit critical=biofilter(64%) energy=100
t=87 A1 deposit critical=biofilter(63%) energy=100
t=104 A0 gather critical=biofilter(63%) energy=81
t=105 A1 gather critical=biofilter(63%) energy=81
t=108 A0 gather critical=biofilter(63%) energy=80
t=109 A1 gather critical=biofilter(63%) energy=80
t=112 A0 gather critical=biofilter(63%) energy=80
t=113 A1 gather critical=biofilter(63%) energy=80
t=116 A0 gather critical=biofilter(62%) energy=79
t=117 A1 gather critical=biofilter(62%) energy=79
t=170 A0 noop critical=biofilter(60%) energy=91
t=171 A1 noop critical=biofilter(60%) energy=91
t=172 A0 process critical=biofilter(60%) energy=92
t=173 A1 process critical=biofilter(60%) energy=92
t=178 A0 deposit critical=power(60%) energy=97
t=179 A1 deposit critical=power(60%) energy=97
t=180 A0 process critical=power(60%) energy=99
t=181 A1 process critical=power(60%) energy=99
t=186 A0 deposit critical=power(59%) energy=100
t=187 A1 deposit critical=power(59%) energy=100
t=188 A0 process critical=power(59%) energy=100
t=189 A1 process critical=power(59%) energy=100
t=194 A0 deposit critical=power(58%) energy=100
t=195 A1 deposit critical=power(58%) energy=100
t=196 A0 process critical=power(58%) energy=100
t=197 A1 process critical=power(57%) energy=100
t=202 A0 deposit critical=power(57%) energy=100
t=203 A1 deposit critical=power(57%) energy=100
t=216 A0 gather critical=power(55%) energy=86
t=217 A1 gather critical=power(55%) energy=86
t=220 A0 gather critical=power(54%) energy=86
t=221 A1 gather critical=power(54%) energy=86
t=224 A0 gather critical=power(54%) energy=86
t=225 A1 gather critical=power(54%) energy=86
t=228 A0 gather critical=power(53%) energy=85
t=229 A1 gather critical=power(53%) energy=85
t=264 A0 noop critical=power(49%) energy=90
t=265 A1 noop critical=power(49%) energy=90
t=266 A0 process critical=power(48%) energy=92
t=267 A1 process critical=power(48%) energy=92
t=272 A0 deposit critical=power(48%) energy=97
t=273 A1 deposit critical=power(58%) energy=97
t=274 A0 process critical=power(67%) energy=99
t=275 A1 process critical=power(67%) energy=99
t=280 A0 deposit critical=power(67%) energy=100
t=281 A1 deposit critical=power(76%) energy=100
t=282 A0 process critical=thermal(84%) energy=100
t=283 A1 process critical=thermal(84%) energy=100
t=288 A0 deposit critical=thermal(84%) energy=100
t=289 A1 deposit critical=thermal(84%) energy=100
t=290 A0 process critical=thermal(84%) energy=100
t=291 A1 process critical=thermal(84%) energy=100
t=296 A0 deposit critical=thermal(83%) energy=100
t=297 A1 deposit critical=thermal(83%) energy=100
t=308 A0 gather critical=thermal(82%) energy=88
t=309 A1 gather critical=thermal(82%) energy=88
t=337 A0 noop critical=thermal(80%) energy=91
t=338 A1 noop critical=thermal(80%) energy=91
t=339 A0 process critical=thermal(80%) energy=93
t=340 A1 process critical=thermal(80%) energy=93
t=345 A0 deposit critical=thermal(79%) energy=97
t=346 A1 deposit critical=thermal(83%) energy=97
t=357 A0 gather critical=thermal(85%) energy=88
t=358 A1 gather critical=thermal(85%) energy=88
t=387 A0 noop critical=thermal(83%) energy=91
t=388 A1 noop critical=thermal(83%) energy=91
t=389 A0 process critical=thermal(83%) energy=93
t=390 A1 process critical=thermal(82%) energy=93
t=395 A0 deposit critical=thermal(82%) energy=97
t=396 A1 deposit critical=thermal(85%) energy=97
t=409 A0 gather critical=power(85%) energy=85
t=410 A1 gather critical=power(85%) energy=85
t=413 A0 gather critical=power(85%) energy=85
t=414 A1 gather critical=power(85%) energy=85
t=417 A0 gather critical=power(84%) energy=85
t=418 A1 gather critical=power(84%) energy=85
t=421 A0 gather critical=power(84%) energy=84
t=422 A1 gather critical=power(84%) energy=84
t=458 A0 noop critical=power(79%) energy=90
t=459 A1 noop critical=power(79%) energy=90
t=460 A0 process critical=power(79%) energy=92
t=461 A1 process critical=power(78%) energy=92
t=466 A0 deposit critical=power(78%) energy=97
t=467 A1 deposit critical=thermal(83%) energy=97
t=468 A0 process critical=thermal(83%) energy=99
t=469 A1 process critical=thermal(83%) energy=99
t=474 A0 deposit critical=thermal(82%) energy=100
t=475 A1 deposit critical=thermal(82%) energy=100
t=476 A0 process critical=thermal(82%) energy=100
t=477 A1 process critical=thermal(82%) energy=100
t=482 A0 deposit critical=thermal(82%) energy=100
t=483 A1 deposit critical=thermal(82%) energy=100
t=484 A0 process critical=thermal(82%) energy=100
t=485 A1 process critical=thermal(81%) energy=100
t=490 A0 deposit critical=thermal(81%) energy=100
t=491 A1 deposit critical=thermal(81%) energy=100
t=502 A0 gather critical=thermal(80%) energy=88
t=503 A1 gather critical=thermal(80%) energy=88
t=531 A0 noop critical=thermal(78%) energy=91
t=532 A1 noop critical=thermal(78%) energy=91
t=533 A0 process critical=thermal(78%) energy=93
t=534 A1 process critical=thermal(78%) energy=93
t=539 A0 deposit critical=thermal(77%) energy=97
t=540 A1 deposit critical=thermal(80%) energy=97
t=551 A0 gather critical=thermal(83%) energy=88
t=552 A1 gather critical=thermal(83%) energy=88
t=581 A0 noop critical=thermal(80%) energy=91
t=582 A1 noop critical=thermal(80%) energy=91
t=583 A0 process critical=thermal(80%) energy=93
t=584 A1 process critical=thermal(80%) energy=93
t=589 A0 deposit critical=thermal(80%) energy=97
t=590 A1 deposit critical=thermal(83%) energy=97
t=607 A0 gather critical=power(85%) energy=80
t=608 A1 gather critical=power(85%) energy=80
t=611 A0 gather critical=power(84%) energy=79
t=612 A1 gather critical=power(84%) energy=79
t=615 A0 gather critical=power(84%) energy=78
t=616 A1 gather critical=power(84%) energy=78
t=619 A0 gather critical=power(83%) energy=78
t=620 A1 gather critical=power(83%) energy=78
t=675 A0 noop critical=power(76%) energy=91
t=676 A1 noop critical=power(76%) energy=91
t=677 A0 process critical=power(76%) energy=93
t=678 A1 process critical=power(75%) energy=93
t=683 A0 deposit critical=power(75%) energy=97
t=684 A1 deposit critical=power(75%) energy=97
t=685 A0 process critical=power(75%) energy=99
t=686 A1 process critical=power(74%) energy=99
t=691 A0 deposit critical=power(74%) energy=100
t=692 A1 deposit critical=power(74%) energy=100
t=693 A0 process critical=power(73%) energy=100
t=694 A1 process critical=power(73%) energy=100
t=699 A0 deposit critical=power(73%) energy=100
t=700 A1 deposit critical=power(73%) energy=100
t=701 A0 process critical=power(72%) energy=100
t=702 A1 process critical=power(72%) energy=100
t=707 A0 deposit critical=power(72%) energy=100
t=708 A1 deposit critical=power(72%) energy=100
t=721 A0 gather critical=power(70%) energy=86
t=722 A1 gather critical=power(70%) energy=86
t=725 A0 gather critical=power(69%) energy=86
t=726 A1 gather critical=power(69%) energy=86
t=760 A0 noop critical=power(65%) energy=90
t=761 A1 noop critical=power(65%) energy=90
t=762 A0 process critical=power(64%) energy=92
t=763 A1 process critical=power(64%) energy=92
t=768 A0 deposit critical=power(64%) energy=97
t=769 A1 deposit critical=power(74%) energy=97
t=770 A0 process critical=biofilter(79%) energy=98
t=771 A1 process critical=biofilter(79%) energy=98
t=776 A0 deposit critical=biofilter(79%) energy=100
t=777 A1 deposit critical=biofilter(79%) energy=100
t=794 A0 gather critical=biofilter(78%) energy=81
t=795 A1 gather critical=biofilter(78%) energy=81
t=798 A0 gather critical=biofilter(78%) energy=80
t=799 A1 gather critical=biofilter(78%) energy=80
t=802 A0 gather critical=biofilter(78%) energy=80
t=803 A1 gather critical=biofilter(78%) energy=80
t=806 A0 gather critical=biofilter(78%) energy=79
t=807 A1 gather critical=biofilter(78%) energy=79
t=860 A0 noop critical=biofilter(76%) energy=91
t=861 A1 noop critical=biofilter(76%) energy=91
t=862 A0 process critical=biofilter(76%) energy=92
t=863 A1 process critical=biofilter(76%) energy=92
t=868 A0 deposit critical=biofilter(76%) energy=97
t=869 A1 deposit critical=power(77%) energy=97
t=870 A0 process critical=power(77%) energy=99
t=871 A1 process critical=power(77%) energy=99
t=876 A0 deposit critical=power(76%) energy=100
t=877 A1 deposit critical=power(76%) energy=100
t=878 A0 process critical=power(76%) energy=100
t=879 A1 process critical=power(76%) energy=100
t=884 A0 deposit critical=power(75%) energy=100
t=885 A1 deposit critical=power(75%) energy=100
t=886 A0 process critical=power(75%) energy=100
t=887 A1 process critical=power(75%) energy=100
t=892 A0 deposit critical=power(74%) energy=100
t=893 A1 deposit critical=power(74%) energy=100
t=906 A0 gather critical=power(72%) energy=86
t=907 A1 gather critical=power(72%) energy=86
t=941 A0 noop critical=power(68%) energy=91
t=942 A1 noop critical=power(67%) energy=91
t=943 A0 process critical=power(67%) energy=92
t=944 A1 process critical=power(67%) energy=92
t=949 A0 deposit critical=power(67%) energy=97
t=950 A1 deposit critical=power(73%) energy=97
t=963 A0 gather critical=power(75%) energy=85
t=964 A1 gather critical=power(75%) energy=85
t=999 A0 noop critical=power(70%) energy=90
t=1000 A1 noop critical=power(70%) energy=90
t=1001 A0 process critical=power(70%) energy=92
t=1002 A1 process critical=power(70%) energy=92
t=1007 A0 deposit critical=power(69%) energy=97
t=1008 A1 deposit critical=power(72%) energy=97
t=1021 A0 gather critical=power(74%) energy=85
t=1022 A1 gather critical=power(74%) energy=85
t=1058 A0 noop critical=power(69%) energy=91
t=1059 A1 noop critical=power(69%) energy=91
t=1060 A0 process critical=power(69%) energy=93
t=1061 A1 process critical=power(69%) energy=93
t=1066 A0 deposit critical=power(68%) energy=97
t=1067 A1 deposit critical=power(71%) energy=97
t=1078 A0 gather critical=thermal(70%) energy=87
t=1079 A1 gather critical=thermal(70%) energy=87
t=1108 A0 noop critical=thermal(68%) energy=91
t=1109 A1 noop critical=thermal(68%) energy=91
t=1110 A0 process critical=thermal(68%) energy=93
t=1111 A1 process critical=thermal(68%) energy=93
t=1116 A0 deposit critical=thermal(67%) energy=97
t=1117 A1 deposit critical=power(68%) energy=97
t=1130 A0 gather critical=power(66%) energy=85
t=1131 A1 gather critical=power(66%) energy=85
t=1166 A0 noop critical=power(61%) energy=90
t=1167 A1 noop critical=power(61%) energy=90
t=1168 A0 process critical=power(61%) energy=92
t=1169 A1 process critical=power(61%) energy=92
t=1174 A0 deposit critical=power(60%) energy=97
t=1175 A1 deposit critical=power(67%) energy=97
t=1188 A0 gather critical=power(69%) energy=85
t=1189 A1 gather critical=power(68%) energy=85
t=1224 A0 noop critical=power(64%) energy=90
t=1225 A1 noop critical=power(64%) energy=90
t=1226 A0 process critical=power(64%) energy=92
t=1227 A1 process critical=power(63%) energy=92
t=1232 A0 deposit critical=power(63%) energy=97
t=1233 A1 deposit critical=power(66%) energy=97
t=1244 A0 gather critical=thermal(67%) energy=87
t=1245 A1 gather critical=thermal(67%) energy=87
t=1274 A0 noop critical=power(64%) energy=90
t=1275 A1 noop critical=power(64%) energy=90
t=1276 A0 process critical=power(64%) energy=92
t=1277 A1 process critical=power(64%) energy=92
t=1282 A0 deposit critical=power(63%) energy=97
t=1283 A1 deposit critical=power(63%) energy=97
t=1296 A0 gather critical=power(61%) energy=85
t=1297 A1 gather critical=power(61%) energy=85
t=1333 A0 noop critical=power(56%) energy=91
t=1334 A1 noop critical=power(56%) energy=91
t=1335 A0 process critical=power(56%) energy=92
t=1336 A1 process critical=power(56%) energy=92
t=1341 A0 deposit critical=power(55%) energy=97
t=1342 A1 deposit critical=power(62%) energy=97
t=1355 A0 gather critical=power(63%) energy=85
t=1356 A1 gather critical=power(63%) energy=85
t=1391 A0 noop critical=power(59%) energy=90
t=1392 A1 noop critical=power(58%) energy=90
t=1393 A0 process critical=power(58%) energy=92
t=1394 A1 process critical=power(58%) energy=92
t=1399 A0 deposit critical=power(58%) energy=97
t=1400 A1 deposit critical=power(61%) energy=97
t=1411 A0 gather critical=thermal(60%) energy=87
t=1412 A1 gather critical=thermal(60%) energy=87
t=1441 A0 noop critical=thermal(58%) energy=90
t=1442 A1 noop critical=thermal(58%) energy=90
t=1443 A0 process critical=thermal(58%) energy=92
t=1444 A1 process critical=thermal(58%) energy=92
t=1449 A0 deposit critical=thermal(57%) energy=97
t=1450 A1 deposit critical=power(58%) energy=97
t=1463 A0 gather critical=power(56%) energy=85
t=1464 A1 gather critical=power(56%) energy=85
t=1499 A0 noop critical=power(51%) energy=90
t=1500 A1 noop critical=power(51%) energy=90
t=1501 A0 process critical=power(51%) energy=92
t=1502 A1 process critical=power(51%) energy=92
t=1507 A0 deposit critical=power(50%) energy=97
t=1508 A1 deposit critical=power(57%) energy=97
t=1519 A0 gather critical=thermal(58%) energy=87
t=1520 A1 gather critical=power(58%) energy=87
t=1549 A0 noop critical=power(55%) energy=90
t=1550 A1 noop critical=power(54%) energy=90
t=1551 A0 process critical=power(54%) energy=92
t=1552 A1 process critical=power(54%) energy=92
t=1557 A0 deposit critical=power(53%) energy=97
t=1558 A1 deposit critical=power(53%) energy=97
t=1571 A0 gather critical=power(52%) energy=85
t=1572 A1 gather critical=power(52%) energy=85
t=1608 A0 noop critical=power(47%) energy=91
t=1609 A1 noop critical=power(47%) energy=91
t=1610 A0 process critical=power(47%) energy=92
t=1611 A1 process critical=power(46%) energy=92
t=1616 A0 deposit critical=power(46%) energy=97
t=1617 A1 deposit critical=power(52%) energy=97
t=1630 A0 gather critical=power(54%) energy=85
t=1631 A1 gather critical=power(54%) energy=85
t=1666 A0 noop critical=power(49%) energy=90
t=1667 A1 noop critical=power(49%) energy=90
t=1668 A0 process critical=power(49%) energy=92
t=1669 A1 process critical=power(49%) energy=92
t=1674 A0 deposit critical=power(48%) energy=97
t=1675 A1 deposit critical=power(51%) energy=97
t=1686 A0 gather critical=thermal(52%) energy=87
t=1687 A1 gather critical=thermal(52%) energy=87
t=1716 A0 noop critical=power(49%) energy=90
t=1717 A1 noop critical=power(49%) energy=90
t=1718 A0 process critical=power(49%) energy=92
t=1719 A1 process critical=power(49%) energy=92
t=1724 A0 deposit critical=power(48%) energy=97
t=1725 A1 deposit critical=power(48%) energy=97
t=1738 A0 gather critical=power(46%) energy=85
t=1739 A1 gather critical=power(46%) energy=85
t=1775 A0 noop critical=power(42%) energy=91
t=1776 A1 noop critical=power(41%) energy=91
t=1777 A0 process critical=power(41%) energy=93
t=1778 A1 process critical=power(41%) energy=93
t=1783 A0 deposit critical=power(40%) energy=97
t=1784 A1 deposit critical=power(47%) energy=97
t=1797 A0 gather critical=power(49%) energy=85
t=1798 A1 gather critical=power(49%) energy=85
t=1833 A0 noop critical=power(44%) energy=90
t=1834 A1 noop critical=power(44%) energy=90
t=1835 A0 process critical=power(44%) energy=92
t=1836 A1 process critical=power(44%) energy=92
t=1841 A0 deposit critical=power(43%) energy=97
t=1842 A1 deposit critical=thermal(46%) energy=97
t=1853 A0 gather critical=thermal(45%) energy=87
t=1854 A1 gather critical=thermal(45%) energy=87
t=1883 A0 noop critical=thermal(43%) energy=90
t=1884 A1 noop critical=thermal(43%) energy=90
t=1885 A0 process critical=thermal(43%) energy=92
t=1886 A1 process critical=thermal(42%) energy=92
t=1891 A0 deposit critical=thermal(42%) energy=97
t=1892 A1 deposit critical=power(43%) energy=97
t=1905 A0 gather critical=power(41%) energy=85
t=1906 A1 gather critical=power(41%) energy=85
t=1941 A0 noop critical=power(36%) energy=90
t=1942 A1 noop critical=power(36%) energy=90
t=1943 A0 process critical=power(36%) energy=92
t=1944 A1 process critical=power(36%) energy=92
t=1949 A0 deposit critical=power(35%) energy=97
t=1950 A1 deposit critical=power(42%) energy=97
t=1961 A0 gather critical=thermal(43%) energy=87
t=1962 A1 gather critical=thermal(43%) energy=87
t=1991 A0 noop critical=power(40%) energy=90
t=1992 A1 noop critical=power(40%) energy=90
t=1993 A0 process critical=power(40%) energy=92
t=1994 A1 process critical=power(39%) energy=92
t=1999 A0 deposit critical=power(39%) energy=97
t=2000 A1 deposit critical=power(39%) energy=97
t=2013 A0 gather critical=power(37%) energy=85
t=2014 A1 gather critical=power(37%) energy=85
t=2050 A0 noop critical=power(32%) energy=91
t=2051 A1 noop critical=power(32%) energy=91
t=2052 A0 process critical=power(32%) energy=92
t=2053 A1 process critical=power(32%) energy=92
t=2058 A0 deposit critical=power(31%) energy=97
t=2059 A1 deposit critical=power(38%) energy=97
t=2061 A1 move_to critical=power(41%) energy=99
t=2072 A0 gather critical=power(39%) energy=85
t=2073 A1 gather critical=power(39%) energy=85
t=2108 A0 noop critical=power(35%) energy=90
t=2109 A1 noop critical=power(34%) energy=90
t=2110 A0 process critical=power(34%) energy=92
t=2111 A1 process critical=power(34%) energy=92
t=2116 A0 deposit critical=power(33%) energy=97
t=2117 A1 deposit critical=power(37%) energy=97
t=2128 A0 gather critical=thermal(36%) energy=87
t=2129 A1 gather critical=thermal(36%) energy=87
t=2158 A0 noop critical=thermal(34%) energy=90
t=2159 A1 noop critical=thermal(34%) energy=90
t=2160 A0 process critical=thermal(34%) energy=92
t=2161 A1 process critical=thermal(34%) energy=92
t=2166 A0 deposit critical=thermal(33%) energy=97
t=2167 A1 deposit critical=power(33%) energy=97
t=2180 A0 gather critical=power(32%) energy=85
t=2181 A1 gather critical=power(32%) energy=85
t=2216 A0 noop critical=power(27%) energy=90
t=2217 A1 noop critical=power(27%) energy=90
t=2218 A0 process critical=power(27%) energy=92
t=2219 A1 process critical=power(27%) energy=92
t=2224 A0 deposit critical=power(26%) energy=97
t=2225 A1 deposit critical=power(32%) energy=97
t=2236 A0 gather critical=power(34%) energy=87
t=2237 A1 gather critical=power(34%) energy=87
t=2266 A0 noop critical=power(30%) energy=90
t=2267 A1 noop critical=power(30%) energy=90
t=2268 A0 process critical=power(30%) energy=92
t=2269 A1 process critical=power(30%) energy=92
t=2274 A0 deposit critical=power(29%) energy=97
t=2275 A1 deposit critical=power(29%) energy=97
t=2288 A0 gather critical=power(28%) energy=85
t=2289 A1 gather critical=power(27%) energy=85
t=2325 A0 noop critical=power(23%) energy=91
t=2326 A1 noop critical=power(23%) energy=91
t=2327 A0 process critical=power(22%) energy=92
t=2328 A1 process critical=power(22%) energy=92
t=2333 A0 deposit critical=power(22%) energy=97
t=2334 A1 deposit critical=power(28%) energy=97
t=2347 A0 gather critical=power(30%) energy=85
t=2348 A1 gather critical=power(30%) energy=85
t=2383 A0 noop critical=power(25%) energy=90
t=2384 A1 noop critical=power(25%) energy=90
t=2385 A0 process critical=power(25%) energy=92
t=2386 A1 process critical=power(25%) energy=92
t=2391 A0 deposit critical=power(24%) energy=97
t=2392 A1 deposit critical=power(27%) energy=97
t=2403 A0 gather critical=thermal(28%) energy=87
t=2404 A1 gather critical=thermal(28%) energy=87
t=2433 A0 noop critical=power(25%) energy=90
t=2434 A1 noop critical=power(25%) energy=90
t=2435 A0 process critical=power(25%) energy=92
t=2436 A1 process critical=power(25%) energy=92
t=2441 A0 deposit critical=power(24%) energy=97
t=2442 A1 deposit critical=power(24%) energy=97
t=2455 A0 gather critical=power(22%) energy=85
t=2456 A1 gather critical=power(22%) energy=85
t=2492 A0 noop critical=power(17%) energy=91
t=2493 A1 noop critical=power(17%) energy=91
t=2494 A0 process critical=power(17%) energy=93
t=2495 A1 process critical=power(17%) energy=93
t=2500 A0 deposit critical=power(16%) energy=97
t=2501 A1 deposit critical=power(23%) energy=97
t=2514 A0 gather critical=power(25%) energy=85
t=2515 A1 gather critical=power(24%) energy=85
t=2550 A0 noop critical=power(20%) energy=90
t=2551 A1 noop critical=power(20%) energy=90
t=2552 A0 process critical=power(20%) energy=92
t=2553 A1 process critical=power(19%) energy=92
t=2558 A0 deposit critical=power(19%) energy=97
t=2559 A1 deposit critical=thermal(22%) energy=97
t=2570 A0 gather critical=thermal(21%) energy=87
t=2571 A1 gather critical=thermal(21%) energy=87
t=2600 A0 noop critical=thermal(19%) energy=90
t=2601 A1 noop critical=thermal(19%) energy=90
t=2602 A0 process critical=thermal(18%) energy=92
t=2603 A1 process critical=thermal(18%) energy=92
t=2608 A0 deposit critical=thermal(18%) energy=97
t=2609 A1 deposit critical=power(19%) energy=97
t=2622 A0 gather critical=power(17%) energy=85
t=2623 A1 gather critical=power(17%) energy=85
t=2658 A0 noop critical=power(12%) energy=90
t=2659 A1 noop critical=power(12%) energy=90
t=2660 A0 process critical=power(12%) energy=92
t=2661 A1 process critical=power(12%) energy=92
t=2666 A0 deposit critical=power(11%) energy=97
t=2667 A1 deposit critical=power(18%) energy=97
t=2678 A0 gather critical=thermal(19%) energy=87
t=2679 A1 gather critical=thermal(19%) energy=87
t=2708 A0 noop critical=power(16%) energy=90
t=2709 A1 noop critical=power(16%) energy=90
t=2710 A0 process critical=power(16%) energy=92
t=2711 A1 process critical=power(15%) energy=92
t=2716 A0 deposit critical=power(15%) energy=97
t=2717 A1 deposit critical=power(15%) energy=97
t=2730 A0 gather critical=power(13%) energy=85
t=2731 A1 gather critical=power(13%) energy=85
t=2767 A0 noop critical=power(8%) energy=91
t=2768 A1 noop critical=power(8%) energy=91
t=2769 A0 process critical=power(8%) energy=92
t=2770 A1 process critical=power(8%) energy=92
t=2775 A0 deposit critical=power(7%) energy=97
t=2776 A1 deposit critical=power(14%) energy=97
t=2789 A0 gather critical=power(15%) energy=85
t=2790 A1 gather critical=power(15%) energy=85
t=2825 A0 noop critical=power(10%) energy=90
t=2826 A1 noop critical=power(10%) energy=90
t=2827 A0 process critical=power(10%) energy=92
t=2828 A1 process critical=power(10%) energy=92
t=2833 A0 deposit critical=power(9%) energy=97
t=2834 A1 deposit critical=power(13%) energy=97
t=2845 A0 gather critical=thermal(12%) energy=87
t=2846 A1 gather critical=thermal(12%) energy=87
t=2875 A0 noop critical=thermal(10%) energy=90
t=2876 A1 noop critical=thermal(10%) energy=90
t=2877 A0 process critical=thermal(10%) energy=92
t=2878 A1 process critical=thermal(10%) energy=92
t=2883 A0 deposit critical=thermal(9%) energy=97
t=2884 A1 deposit critical=power(9%) energy=97
t=2897 A0 gather critical=power(8%) energy=85
t=2898 A1 gather critical=power(8%) energy=85
t=2933 A0 noop critical=power(3%) energy=90
t=2934 A1 noop critical=power(3%) energy=90
t=2935 A0 process critical=power(3%) energy=92
t=2936 A1 process critical=power(3%) energy=92
t=2941 A0 deposit critical=power(2%) energy=97
t=2942 A1 deposit critical=power(8%) energy=97
t=2953 A0 gather critical=power(10%) energy=87
t=2954 A1 gather critical=power(10%) energy=87
t=2983 A0 noop critical=power(6%) energy=90
t=2984 A1 noop critical=power(6%) energy=90
t=2985 A0 process critical=power(6%) energy=92
t=2986 A1 process critical=power(6%) energy=92
t=2991 A0 deposit critical=power(5%) energy=97
t=2992 A1 deposit critical=power(5%) energy=97
t=3005 A0 gather critical=power(3%) energy=85
t=3006 A1 gather critical=power(3%) energy=85
t=3042 A0 noop critical=power(0%) energy=91
t=3043 A1 noop critical=power(0%) energy=91
t=3044 A0 process critical=power(0%) energy=92
t=3045 A1 process critical=power(0%) energy=92
t=3063 A0 deposit critical=power(0%) energy=100
t=3065 A1 deposit critical=power(6%) energy=100
t=3076 A0 gather critical=thermal(7%) energy=86
t=3077 A1 gather critical=thermal(7%) energy=88
t=3106 A1 noop critical=power(4%) energy=91
t=3107 A1 process critical=power(4%) energy=92
t=3111 A0 noop critical=power(4%) energy=91
t=3112 A0 process critical=power(4%) energy=91
t=3113 A1 deposit critical=power(3%) energy=96
t=3118 A0 deposit critical=power(3%) energy=96
t=3126 A1 gather critical=power(5%) energy=84
t=3131 A0 gather critical=power(4%) energy=83
t=3164 A1 noop critical=power(0%) energy=91
t=3165 A1 process critical=power(0%) energy=91
t=3169 A0 noop critical=power(0%) energy=90
t=3170 A0 process critical=power(0%) energy=91
t=3185 A1 deposit critical=power(0%) energy=100
t=3188 A0 deposit critical=thermal(2%) energy=100
t=3196 A1 gather critical=thermal(1%) energy=88
t=3199 A0 gather critical=thermal(1%) energy=88
t=3273 A1 noop critical=thermal(0%) energy=90
t=3274 A1 process critical=thermal(0%) energy=90
t=3276 A0 noop critical=thermal(0%) energy=90
t=3277 A0 process critical=thermal(0%) energy=90
t=3293 A1 deposit critical=thermal(0%) energy=94
t=3297 A0 deposit critical=power(0%) energy=97
t=3306 A1 gather critical=power(0%) energy=81
t=3311 A0 gather critical=power(0%) energy=84
t=3347 A1 noop critical=power(0%) energy=91
t=3348 A0 noop critical=power(0%) energy=90
t=3349 A1 process critical=power(0%) energy=92
t=3350 A0 process critical=power(0%) energy=92
t=3369 A1 deposit critical=power(0%) energy=100
t=3370 A0 deposit critical=thermal(1%) energy=100
t=3381 A1 gather critical=thermal(0%) energy=88
t=3382 A0 gather critical=thermal(0%) energy=88
t=3458 A1 noop critical=thermal(0%) energy=90
t=3459 A0 noop critical=thermal(0%) energy=90
t=3460 A1 process critical=thermal(0%) energy=91
t=3461 A0 process critical=thermal(0%) energy=91
t=3479 A1 deposit critical=thermal(0%) energy=94
t=3481 A0 deposit critical=power(0%) energy=96
t=3492 A1 gather critical=power(0%) energy=81
t=3494 A0 gather critical=power(0%) energy=83
