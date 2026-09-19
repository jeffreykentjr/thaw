## H. HEADER
t=0-10231 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k48/s10_a1 controller=dp_replay condition=dp_replay_E160S130B50_k48 config=econ_m160_s130_b50_1x arm=k48 K=48 jitter_cv=0.5 seed=10
t=0-10231 outcome=loss survival=10231/18000 realized_gap=54.30 cv=0.63 dispatches=189 log_steps=0 deposits(bin)=52
t=0-10231 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-10231 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-10231 digest_version=1.1 est_tokens=945 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=16 P=17 B=14 (OBS t=2017) I=100.0
t=3600 20% T=15 P=2 B=18 (OBS t=3526) I=100.0
t=5400 30% T=6 P=8 B=13 (OBS t=5527) I=86.2
t=7200 40% T=18 P=3 B=9 (OBS t=7004) I=46.6
t=9000 50% T=6 P=10 B=11 (OBS t=9015) I=23.3
t=3761 integrity first < 100 (99.90)
t=10231 integrity floor 0.00
t=10231 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1499 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 557t in 4 spans
t=1499-3201 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 647t in 4 spans
t=3201-4557 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 277t in 3 spans
t=4557-6188 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 521t in 4 spans
t=6188-7935 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 539t in 4 spans
t=7935-9419 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 562t in 4 spans
t=9419-10249 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 ?t
t=0-10231 A0 SUMMARY cycles=7 gathers/trip={4: 7} zone_lanes={'T': 4, 'B/T': 16, 'P': 8} mean_cycle=1461t idle=3103t (30.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=46-1676 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 640t in 4 spans (long: t=927-1218)
t=1676-3056 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 620t in 4 spans
t=3056-4418 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 428t in 4 spans
t=4418-5865 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 286t in 3 spans
t=5865-7203 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 407t in 4 spans
t=7203-8651 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 357t in 4 spans
t=8651-10230 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 486t in 4 spans
t=10230-10249 A1.C8 Z0>? ?t | ABORTED no gather
t=0-10231 A1 SUMMARY cycles=8 gathers/trip={0: 1, 4: 7} zone_lanes={'P': 16, 'T': 4, 'B/T': 8} mean_cycle=1275t idle=3250t (31.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=3761-3898 E.1 integrity 100.0->86.2 (declining)
t=6338-6733 E.2 integrity 86.2->46.6 (declining)
t=7953-8185 E.3 integrity 46.6->23.3 (declining)
t=10000-10231 E.4 integrity 23.3->0.0 (declining)
t=10249 E.5 end of metrics log outcome=loss
t=10231 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=23 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=26 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=23 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=25 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=23 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=17 | per-agent 
t=0-10231 no critical-lane priority flips
t=0-10231 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
