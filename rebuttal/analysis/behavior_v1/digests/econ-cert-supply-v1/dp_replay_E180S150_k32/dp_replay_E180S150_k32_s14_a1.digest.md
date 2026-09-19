## H. HEADER
t=0-9447 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k32/s14_a1 controller=dp_replay condition=dp_replay_E180S150_k32 config=econ_m180_s150_1x arm=k32 K=32 jitter_cv=0.5 seed=14
t=0-9447 outcome=loss survival=9447/18000 realized_gap=45.78 cv=0.90 dispatches=207 log_steps=0 deposits(bin)=57
t=0-9447 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-9447 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-9447 digest_version=1.1 est_tokens=949 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=14 P=15 B=14 (OBS t=2015) I=100.0
t=3600 20% T=13 P=10 B=17 (OBS t=3520) I=100.0
t=5400 30% T=8 P=6 B=21 (OBS t=5505) I=76.9
t=7200 40% T=10 P=10 B=16 (OBS t=7023) I=76.9
t=9000 50% T=7 P=0 B=18 (OBS t=9034) I=44.7
t=4427 integrity first < 100 (99.90)
t=9447 integrity floor 0.00
t=9447 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1141 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 375t in 4 spans
t=1141-2543 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 416t in 4 spans
t=2543-3845 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 249t in 3 spans
t=3845-5112 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 394t in 4 spans
t=5112-6551 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 421t in 4 spans
t=6551-7706 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 343t in 4 spans
t=7706-9114 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 277t in 4 spans
t=9114-9452 A0.C8 Z0>Z1 229t | gather x2 Z1(B/T)x2
t=0-9447 A0 SUMMARY cycles=8 gathers/trip={2: 1, 4: 7} zone_lanes={'T': 4, 'B/T': 18, 'P': 8} mean_cycle=1179t idle=2475t (26.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=73-1228 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 358t in 4 spans
t=1228-2450 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 349t in 4 spans
t=2450-3715 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 264t in 4 spans
t=3715-4646 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 181t in 3 spans
t=4646-5794 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 316t in 4 spans
t=5794-7010 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 282t in 3 spans
t=7010-8324 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 341t in 4 spans
t=8324-9452 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x1
t=0-9447 A1 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'P': 16, 'B/T': 12, 'T': 4} mean_cycle=1172t idle=2144t (22.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=4427-4657 E.1 integrity 100.0->76.9 (declining)
t=8445-8757 E.2 integrity 76.9->45.4 (declining)
t=8994-9447 E.3 integrity 45.4->0.0 (declining)
t=9452 E.4 end of metrics log outcome=loss
t=9447 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=28 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=29 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=4 | per-agent 
t=0-9447 no critical-lane priority flips
t=0-9447 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
