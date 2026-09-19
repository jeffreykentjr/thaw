## H. HEADER
t=0-6892 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k48/s11_a1 controller=dp_replay condition=dp_replay_E160S130B50_k48 config=econ_m160_s130_b50_1x arm=k48 K=48 jitter_cv=0.5 seed=11
t=0-6892 outcome=loss survival=6892/18000 realized_gap=64.23 cv=0.68 dispatches=108 log_steps=0 deposits(bin)=29
t=0-6892 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-6892 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-6892 digest_version=1.1 est_tokens=730 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=16 P=17 B=14 (OBS t=2054) I=100.0
t=3600 20% T=15 P=2 B=18 (OBS t=3538) I=100.0
t=5400 30% T=3 P=13 B=13 (OBS t=5509) I=32.8
t=3761 integrity first < 100 (99.90)
t=6892 integrity floor 0.00
t=6892 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1440 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 603t in 4 spans
t=1440-3398 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 807t in 4 spans
t=3398-5351 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 817t in 4 spans (long: t=4657-4963)
t=5351-6893 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x3 | idle 503t in 2 spans (long: t=6310-6568)
t=0-6892 A0 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'T': 4, 'B/T': 8, 'P': 4} mean_cycle=1718t idle=2730t (39.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=40-1524 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 490t in 4 spans
t=1524-3338 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 783t in 4 spans
t=3338-5302 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 808t in 4 spans
t=5302-6893 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 577t in 3 spans
t=0-6892 A1 SUMMARY cycles=4 gathers/trip={4: 4} zone_lanes={'P': 8, 'T': 4, 'B/T': 4} mean_cycle=1713t idle=2658t (38.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=3761-4432 E.1 integrity 100.0->32.8 (declining)
t=6001-6305 E.2 integrity 32.8->2.1 (declining)
t=6872-6892 E.3 integrity 2.1->0.0 (declining)
t=6893 E.4 end of metrics log outcome=loss
t=6892 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=23 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=22 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=17 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=17 | per-agent 
t=0-6892 no critical-lane priority flips
t=0-6892 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
