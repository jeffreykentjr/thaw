## H. HEADER
t=0-16244 unit_id=econ-cert-v1/dp_replay_E133_k48/s14_a1 controller=dp_replay condition=dp_replay_E133_k48 config=econ_m133_1x arm=k48 K=48 jitter_cv=0.5 seed=14
t=0-16244 outcome=loss survival=16244/18000 realized_gap=54.65 cv=0.52 dispatches=297 log_steps=0 deposits(bin)=83
t=0-16244 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-16244 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-16244 digest_version=1.1 est_tokens=1241 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=20 B=15 (OBS t=2015) I=100.0
t=3600 20% T=19 P=8 B=22 (OBS t=3570) I=100.0
t=5400 30% T=18 P=16 B=21 (OBS t=5537) I=100.0
t=7200 40% T=20 P=6 B=24 (OBS t=7014) I=100.0
t=9000 50% T=25 P=0 B=27 (OBS t=9066) I=90.2
t=10800 60% T=24 P=1 B=25 (OBS t=11000) I=26.7
t=12600 70% T=16 P=5 B=21 (OBS t=12543) I=11.0
t=14400 80% T=6 P=5 B=19 (OBS t=14511) I=11.0
t=16200 90% T=5 P=1 B=21 (OBS t=16034) I=4.3
t=8903 integrity first < 100 (99.90)
t=16244 integrity floor 0.00
t=16244 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1435 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 634t in 4 spans
t=1435-2710 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 425t in 4 spans
t=2710-4188 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 550t in 4 spans
t=4188-5557 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 378t in 4 spans
t=5557-7154 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 495t in 4 spans
t=7154-8686 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 467t in 4 spans
t=8686-10129 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 393t in 4 spans
t=10129-11538 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 260t in 3 spans
t=11538-13261 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 499t in 4 spans
t=13261-14746 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 469t in 4 spans (long: t=14168-14440)
t=14746-16245 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 560t in 3 spans
t=0-16244 A0 SUMMARY cycles=11 gathers/trip={4: 11} zone_lanes={'T': 8, 'B/T': 20, 'P': 16} mean_cycle=1475t idle=5130t (31.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=98-1626 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 679t in 4 spans
t=1626-3068 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 359t in 4 spans
t=3068-4506 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 548t in 4 spans
t=4506-6197 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 664t in 4 spans (long: t=5736-5993)
t=6197-7439 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 427t in 4 spans
t=7439-9134 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 586t in 4 spans (long: t=8856-9115)
t=9134-10493 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 352t in 4 spans
t=10493-12090 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 385t in 4 spans
t=12090-13674 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 410t in 4 spans
t=13674-15690 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 667t in 4 spans (long: t=15397-15671)
t=15690-16245 A1.C11 Z0>Z3 150t | gather x3 Z3(P)x3
t=0-16244 A1 SUMMARY cycles=11 gathers/trip={3: 1, 4: 10} zone_lanes={'P': 27, 'B/T': 16} mean_cycle=1468t idle=5155t (31.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=8903-9635 E.1 integrity 100.0->26.7 (declining)
t=11099-11255 E.2 integrity 26.7->11.0 (declining)
t=16134-16244 E.3 integrity 11.0->0.0 (declining)
t=16245 E.4 end of metrics log outcome=loss
t=16244 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=25 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=28 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=24 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=23 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=22 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=25 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=23 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=22 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=22 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=0 | per-agent 
t=0-16244 no critical-lane priority flips
t=0-16244 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
