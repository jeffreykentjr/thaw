## H. HEADER
t=0-5427 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k40/s5_a1 controller=dp_replay condition=dp_replay_E180S150_k40 config=econ_m180_s150_1x arm=k40 K=40 jitter_cv=0.5 seed=5
t=0-5427 outcome=loss survival=5427/18000 realized_gap=53.94 cv=0.68 dispatches=99 log_steps=0 deposits(bin)=25
t=0-5427 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-5427 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-5427 digest_version=1.1 est_tokens=678 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=17 P=20 B=15 (OBS t=1579) I=100.0
t=3600 20% T=13 P=10 B=11 (OBS t=3559) I=100.0
t=5400 30% buffers n/a I=2.6
t=4427 integrity first < 100 (99.90)
t=5427 integrity floor 0.00
t=5427 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1460 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 582t in 4 spans
t=1460-3164 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 599t in 4 spans
t=3164-4707 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 414t in 4 spans
t=4707-5429 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-5427 A0 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'T': 4, 'B/T': 8, 'P': 4} mean_cycle=1352t idle=1595t (29.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=37-1513 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 594t in 4 spans
t=1513-2958 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 508t in 4 spans
t=2958-4292 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 303t in 4 spans
t=4292-5429 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x2 | idle 167t in 1 spans
t=0-5427 A1 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'P': 8, 'B/T': 4, 'T': 4} mean_cycle=1348t idle=1572t (29.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=4427-5427 E.1 integrity 100.0->0.0 (declining)
t=5429 E.2 end of metrics log outcome=loss
t=5427 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=25 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=24 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=25 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=0 | per-agent 
t=0-5427 no critical-lane priority flips
t=0-5427 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
