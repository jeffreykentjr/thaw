## H. HEADER
t=0-9763 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k32/s5_a1 controller=dp_replay condition=dp_replay_E180S150_k32 config=econ_m180_s150_1x arm=k32 K=32 jitter_cv=0.5 seed=5
t=0-9763 outcome=loss survival=9763/18000 realized_gap=42.57 cv=0.82 dispatches=230 log_steps=0 deposits(bin)=64
t=0-9763 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-9763 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-9763 digest_version=1.1 est_tokens=967 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=20 P=18 B=16 (OBS t=2008) I=100.0
t=3600 20% T=13 P=10 B=25 (OBS t=3509) I=100.0
t=5400 30% T=11 P=9 B=21 (OBS t=5546) I=100.0
t=7200 40% T=9 P=19 B=16 (OBS t=7037) I=100.0
t=9000 50% T=11 P=0 B=18 (OBS t=9027) I=76.2
t=8763 integrity first < 100 (99.90)
t=9763 integrity floor 0.00
t=9763 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1066 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 335t in 4 spans
t=1066-2190 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 326t in 4 spans
t=2190-3416 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 382t in 4 spans
t=3416-4610 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 404t in 4 spans
t=4610-5830 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 280t in 4 spans
t=5830-6839 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 334t in 3 spans
t=6839-8117 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 360t in 4 spans
t=8117-9636 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 297t in 4 spans
t=9636-9766 A0.C9 Z0>Z2 120t | ABORTED no gather
t=0-9763 A0 SUMMARY cycles=9 gathers/trip={0: 1, 4: 8} zone_lanes={'T': 4, 'B/T': 20, 'P': 8} mean_cycle=1083t idle=2718t (27.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=34-1285 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 463t in 4 spans
t=1285-2376 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 383t in 4 spans
t=2376-3582 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 299t in 4 spans
t=3582-4653 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 420t in 4 spans
t=4653-5669 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 240t in 4 spans
t=5669-6711 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 314t in 4 spans
t=6711-7976 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 309t in 4 spans
t=7976-9429 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 260t in 4 spans
t=9429-9766 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-9763 A1 SUMMARY cycles=9 gathers/trip={4: 9} zone_lanes={'P': 20, 'B/T': 12, 'T': 4} mean_cycle=1081t idle=2688t (27.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=8763-9763 E.1 integrity 100.0->0.0 (declining)
t=9766 E.2 end of metrics log outcome=loss
t=9763 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=34 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=28 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=33 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=28 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=11 | per-agent 
t=0-9763 no critical-lane priority flips
t=0-9763 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
