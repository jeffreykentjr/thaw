## H. HEADER
t=0-6511 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k40/s7_a1 controller=dp_replay condition=dp_replay_E180S150_k40 config=econ_m180_s150_1x arm=k40 K=40 jitter_cv=0.5 seed=7
t=0-6511 outcome=loss survival=6511/18000 realized_gap=51.17 cv=0.68 dispatches=124 log_steps=0 deposits(bin)=32
t=0-6511 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-6511 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6511 digest_version=1.1 est_tokens=735 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=14 P=15 B=14 (OBS t=2009) I=100.0
t=3600 20% T=13 P=10 B=11 (OBS t=3543) I=100.0
t=5400 30% T=6 P=3 B=21 (OBS t=5522) I=44.7
t=4427 integrity first < 100 (99.90)
t=6511 integrity floor 0.00
t=6511 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1293 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 469t in 4 spans
t=1293-2680 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 410t in 4 spans
t=2680-4126 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 443t in 4 spans
t=4126-5606 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 618t in 4 spans
t=5606-6513 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t
t=0-6511 A0 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'T': 4, 'B/T': 12, 'P': 4} mean_cycle=1298t idle=1940t (29.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=56-1417 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 483t in 4 spans
t=1417-2801 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 472t in 4 spans
t=2801-4309 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 427t in 4 spans
t=4309-5704 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 579t in 4 spans
t=5704-6513 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t
t=0-6511 A1 SUMMARY cycles=5 gathers/trip={4: 5} zone_lanes={'P': 12, 'B/T': 4, 'T': 4} mean_cycle=1291t idle=1997t (30.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=4427-4979 E.1 integrity 100.0->44.7 (declining)
t=6064-6511 E.2 integrity 44.7->0.0 (declining)
t=6513 E.3 end of metrics log outcome=loss
t=6511 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=28 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=26 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=13 | per-agent 
t=0-6511 no critical-lane priority flips
t=0-6511 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
