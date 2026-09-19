## H. HEADER
t=0-9902 unit_id=econ-cert-v1/dp_replay_E133_k48/s12_a1 controller=dp_replay condition=dp_replay_E133_k48 config=econ_m133_1x arm=k48 K=48 jitter_cv=0.5 seed=12
t=0-9902 outcome=loss survival=9902/18000 realized_gap=59.18 cv=0.63 dispatches=168 log_steps=0 deposits(bin)=47
t=0-9902 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-9902 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-9902 digest_version=1.1 est_tokens=886 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=20 B=15 (OBS t=2031) I=100.0
t=3600 20% T=19 P=8 B=20 (OBS t=3506) I=100.0
t=5400 30% T=9 P=15 B=17 (OBS t=5576) I=98.5
t=7200 40% T=11 P=4 B=24 (OBS t=7011) I=98.5
t=9000 50% T=13 P=2 B=21 (OBS t=9062) I=60.1
t=4513 integrity first < 100 (99.90)
t=9902 integrity floor 0.00
t=9902 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1849 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 908t in 4 spans (long: t=832-1101,t=1580-1830)
t=1849-3601 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 641t in 4 spans
t=3601-5217 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 625t in 4 spans
t=5217-6636 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 432t in 4 spans
t=6636-8114 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 355t in 4 spans
t=8114-9619 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 461t in 4 spans
t=9619-9908 A0.C7 Z0>Z3 150t | gather x1 Z3(P)
t=0-9902 A0 SUMMARY cycles=7 gathers/trip={1: 1, 4: 6} zone_lanes={'T': 4, 'B/T': 16, 'P': 5} mean_cycle=1412t idle=3422t (34.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=34-1911 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 881t in 4 spans
t=1911-3739 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 764t in 4 spans
t=3739-5433 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 633t in 4 spans (long: t=5041-5332)
t=5433-6939 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 423t in 4 spans
t=6939-8353 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 485t in 4 spans
t=8353-9908 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x3 | idle 310t in 2 spans
t=0-9902 A1 SUMMARY cycles=6 gathers/trip={4: 6} zone_lanes={'P': 12, 'B/T': 12} mean_cycle=1646t idle=3496t (35.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=4513-4527 E.1 integrity 100.0->98.5 (declining)
t=7454-7837 E.2 integrity 98.5->60.1 (declining)
t=9301-9902 E.3 integrity 60.1->0.0 (declining)
t=9908 E.4 end of metrics log outcome=loss
t=9902 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=20 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=21 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=20 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=27 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=26 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=7 | per-agent 
t=0-9902 no critical-lane priority flips
t=0-9902 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
