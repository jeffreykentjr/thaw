## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133B50_k32/s30_a1 controller=dp_replay condition=dp_replay_E133B50_k32 config=econ_m133_b50_1x arm=k32 K=32 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=47.40 cv=1.10 dispatches=378 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1325 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=21 B=15 (OBS t=2000) I=100.0
t=3600 20% T=19 P=17 B=22 (OBS t=3509) I=100.0
t=5400 30% T=18 P=16 B=27 (OBS t=5532) I=100.0
t=7200 40% T=29 P=19 B=24 (OBS t=7011) I=100.0
t=9000 50% T=37 P=19 B=19 (OBS t=9013) I=100.0
t=10800 60% T=30 P=19 B=21 (OBS t=11026) I=100.0
t=12600 70% T=22 P=17 B=25 (OBS t=12535) I=100.0
t=14400 80% T=26 P=18 B=23 (OBS t=14506) I=100.0
t=16200 90% T=22 P=22 B=19 (OBS t=16034) I=100.0
t=18000 100% T=18 P=17 B=19 (OBS t=18015) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1206 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 349t in 4 spans
t=1206-2494 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 251t in 4 spans
t=2494-3790 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 480t in 4 spans
t=3790-5085 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 353t in 4 spans
t=5085-6042 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 198t in 4 spans
t=6042-7197 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 261t in 4 spans
t=7197-8412 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 312t in 4 spans
t=8412-9562 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 282t in 4 spans
t=9562-11013 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 201t in 3 spans
t=11013-12311 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 319t in 4 spans
t=12311-13373 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 356t in 4 spans
t=13373-14549 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 206t in 4 spans
t=14549-18002 A0.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 177t in 3 spans
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=3745t (20.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=40-1271 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 386t in 4 spans
t=1271-2574 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 297t in 4 spans
t=2574-3829 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 428t in 4 spans
t=3829-5190 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 353t in 4 spans
t=5190-6394 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 292t in 4 spans
t=6394-7280 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 224t in 4 spans
t=7280-8795 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 520t in 4 spans
t=8795-10217 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 278t in 4 spans
t=10217-11752 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 394t in 4 spans
t=11752-12859 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 293t in 4 spans
t=12859-14252 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 240t in 3 spans
t=14252-15515 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 223t in 4 spans
t=15515-16981 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 588t in 3 spans (long: t=16461-16962)
t=16981-18002 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 194t in 3 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1283t idle=4710t (26.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=27 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=28 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=35 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=27 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=26 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=29 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=28 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=26 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=14 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
