## H. HEADER
t=0-5427 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k48/s3_a1 controller=dp_replay condition=dp_replay_E180S150_k48 config=econ_m180_s150_1x arm=k48 K=48 jitter_cv=0.5 seed=3
t=0-5427 outcome=loss survival=5427/18000 realized_gap=60.00 cv=0.86 dispatches=91 log_steps=0 deposits(bin)=24
t=0-5427 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-5427 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-5427 digest_version=1.1 est_tokens=666 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=14 P=15 B=14 (OBS t=2009) I=100.0
t=3600 20% T=13 P=9 B=11 (OBS t=3575) I=100.0
t=5400 30% buffers n/a I=2.6
t=4427 integrity first < 100 (99.90)
t=5427 integrity floor 0.00
t=5427 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1373 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 378t in 4 spans
t=1373-3120 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 675t in 4 spans
t=3120-4983 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 558t in 4 spans
t=4983-5430 A0.C4 Z0>Z3 150t | gather x3 Z3(P)x3
t=0-5427 A0 SUMMARY cycles=4 gathers/trip={3: 1, 4: 3} zone_lanes={'T': 4, 'B/T': 8, 'P': 3} mean_cycle=1352t idle=1611t (29.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=71-1463 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 323t in 3 spans
t=1463-3157 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 624t in 4 spans
t=3157-5072 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 564t in 4 spans
t=5072-5430 A1.C4 Z0>Z2 120t | gather x2 Z2(T)x2
t=0-5427 A1 SUMMARY cycles=4 gathers/trip={2: 1, 4: 3} zone_lanes={'P': 8, 'B/T': 4, 'T': 2} mean_cycle=1340t idle=1562t (28.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=4427-5427 E.1 integrity 100.0->0.0 (declining)
t=5430 E.2 end of metrics log outcome=loss
t=5427 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=24 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=23 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=19 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=1 | per-agent 
t=0-5427 no critical-lane priority flips
t=0-5427 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
