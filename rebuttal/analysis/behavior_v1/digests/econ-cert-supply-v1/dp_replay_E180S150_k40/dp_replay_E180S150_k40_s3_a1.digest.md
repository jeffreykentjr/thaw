## H. HEADER
t=0-9400 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k40/s3_a1 controller=dp_replay condition=dp_replay_E180S150_k40 config=econ_m180_s150_1x arm=k40 K=40 jitter_cv=0.5 seed=3
t=0-9400 outcome=loss survival=9400/18000 realized_gap=46.51 cv=0.66 dispatches=203 log_steps=0 deposits(bin)=56
t=0-9400 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-9400 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-9400 digest_version=1.1 est_tokens=940 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=14 P=14 B=14 (OBS t=2056) I=100.0
t=3600 20% T=13 P=9 B=11 (OBS t=3582) I=100.0
t=5400 30% T=8 P=6 B=21 (OBS t=5537) I=44.2
t=7200 40% T=10 P=2 B=16 (OBS t=7004) I=44.2
t=9000 50% T=5 P=3 B=18 (OBS t=9006) I=8.0
t=4427 integrity first < 100 (99.90)
t=9400 integrity floor 0.00
t=9400 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1160 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 293t in 3 spans
t=1160-2752 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 556t in 4 spans
t=2752-4267 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 461t in 4 spans
t=4267-5423 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 347t in 4 spans
t=5423-6654 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 343t in 4 spans
t=6654-7929 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 372t in 4 spans
t=7929-9277 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 428t in 4 spans
t=9277-9401 A0.C8 Z0>? ?t | ABORTED no gather
t=0-9400 A0 SUMMARY cycles=8 gathers/trip={0: 1, 4: 7} zone_lanes={'T': 4, 'B/T': 16, 'P': 8} mean_cycle=1172t idle=2800t (29.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=63-1326 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 337t in 4 spans
t=1326-2635 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 501t in 4 spans
t=2635-3992 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 356t in 4 spans
t=3992-5290 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 356t in 4 spans
t=5290-6459 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 477t in 4 spans
t=6459-7551 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 313t in 3 spans
t=7551-8865 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 313t in 4 spans
t=8865-9401 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4
t=0-9400 A1 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'P': 16, 'B/T': 12, 'T': 4} mean_cycle=1167t idle=2696t (28.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=4427-4984 E.1 integrity 100.0->44.2 (declining)
t=8445-8804 E.2 integrity 44.2->8.0 (declining)
t=9321-9400 E.3 integrity 8.0->0.0 (declining)
t=9401 E.4 end of metrics log outcome=loss
t=9400 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=21 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=28 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=31 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=27 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=8 | per-agent 
t=0-9400 no critical-lane priority flips
t=0-9400 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
