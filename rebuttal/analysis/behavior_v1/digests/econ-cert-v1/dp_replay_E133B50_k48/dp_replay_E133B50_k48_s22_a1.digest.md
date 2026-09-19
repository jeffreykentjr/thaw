## H. HEADER
t=0-12341 unit_id=econ-cert-v1/dp_replay_E133B50_k48/s22_a1 controller=dp_replay condition=dp_replay_E133B50_k48 config=econ_m133_b50_1x arm=k48 K=48 jitter_cv=0.5 seed=22
t=0-12341 outcome=loss survival=12341/18000 realized_gap=57.29 cv=0.69 dispatches=216 log_steps=0 deposits(bin)=60
t=0-12341 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-12341 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-12341 digest_version=1.1 est_tokens=1004 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=20 B=15 (OBS t=2027) I=100.0
t=3600 20% T=19 P=8 B=20 (OBS t=3508) I=100.0
t=5400 30% T=9 P=16 B=17 (OBS t=5514) I=100.0
t=7200 40% T=11 P=3 B=24 (OBS t=7063) I=100.0
t=9000 50% T=22 P=0 B=19 (OBS t=9016) I=90.2
t=10800 60% T=27 P=1 B=15 (OBS t=11028) I=56.5
t=8903 integrity first < 100 (99.90)
t=12341 integrity floor 0.00
t=12341 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1694 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 734t in 4 spans (long: t=1416-1675)
t=1694-3474 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 661t in 4 spans
t=3474-4774 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 463t in 4 spans
t=4774-6549 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 597t in 4 spans
t=6549-7585 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 265t in 3 spans
t=7585-9097 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 270t in 4 spans
t=9097-10705 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 566t in 4 spans
t=10705-12351 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 328t in 3 spans
t=0-12341 A0 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'T': 4, 'B/T': 20, 'P': 8} mean_cycle=1541t idle=3884t (31.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=82-1775 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 743t in 4 spans (long: t=1478-1756)
t=1775-3588 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 736t in 4 spans (long: t=2920-3219)
t=3588-4913 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 531t in 4 spans
t=4913-6727 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 618t in 4 spans
t=6727-8275 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 548t in 4 spans (long: t=7823-8092)
t=8275-9620 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 410t in 4 spans
t=9620-11546 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 534t in 4 spans
t=11546-12351 A1.C8 Z0>Z3>Z4 150t | gather x4 Z4(P)x4
t=0-12341 A1 SUMMARY cycles=8 gathers/trip={4: 8} zone_lanes={'P': 20, 'B/T': 12} mean_cycle=1534t idle=4182t (33.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=8903-9118 E.1 integrity 100.0->78.4 (declining)
t=10582-10913 E.2 integrity 78.4->45.2 (declining)
t=11889-12341 E.3 integrity 45.2->0.0 (declining)
t=12351 E.4 end of metrics log outcome=loss
t=12341 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=22 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=20 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=25 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=24 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=26 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=21 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-12341 no critical-lane priority flips
t=0-12341 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
