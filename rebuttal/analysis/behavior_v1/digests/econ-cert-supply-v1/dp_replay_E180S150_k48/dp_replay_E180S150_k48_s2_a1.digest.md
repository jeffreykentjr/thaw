## H. HEADER
t=0-6511 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k48/s2_a1 controller=dp_replay condition=dp_replay_E180S150_k48 config=econ_m180_s150_1x arm=k48 K=48 jitter_cv=0.5 seed=2
t=0-6511 outcome=loss survival=6511/18000 realized_gap=54.16 cv=0.63 dispatches=121 log_steps=0 deposits(bin)=32
t=0-6511 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-6511 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6511 digest_version=1.1 est_tokens=741 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=14 P=15 B=14 (OBS t=2000) I=100.0
t=3600 20% T=13 P=10 B=13 (OBS t=3508) I=100.0
t=5400 30% T=2 P=3 B=21 (OBS t=5544) I=16.6
t=4427 integrity first < 100 (99.90)
t=6511 integrity floor 0.00
t=6511 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1201 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 448t in 3 spans
t=1201-2528 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 407t in 4 spans
t=2528-4222 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 687t in 4 spans (long: t=3696-3954)
t=4222-5999 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 635t in 4 spans
t=5999-6534 A0.C5 Z0>Z1 229t | gather x3 Z1(B/T)x3
t=0-6511 A0 SUMMARY cycles=5 gathers/trip={3: 1, 4: 4} zone_lanes={'T': 4, 'B/T': 11, 'P': 4} mean_cycle=1303t idle=2177t (33.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=125-1344 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 484t in 4 spans
t=1344-2674 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 427t in 4 spans
t=2674-4372 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 676t in 4 spans (long: t=3751-4013)
t=4372-6024 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 615t in 4 spans
t=6024-6534 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4
t=0-6511 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'P': 12, 'B/T': 4, 'T': 4} mean_cycle=1282t idle=2307t (35.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=4427-5260 E.1 integrity 100.0->16.6 (declining)
t=6345-6511 E.2 integrity 16.6->0.0 (declining)
t=6534 E.3 end of metrics log outcome=loss
t=6511 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=20 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=14 | per-agent 
t=0-6511 no critical-lane priority flips
t=0-6511 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
