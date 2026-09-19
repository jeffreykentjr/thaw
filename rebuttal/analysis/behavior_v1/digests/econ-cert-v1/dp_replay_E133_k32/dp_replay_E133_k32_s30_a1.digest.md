## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k32/s30_a1 controller=dp_replay condition=dp_replay_E133_k32 config=econ_m133_1x arm=k32 K=32 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=47.93 cv=1.10 dispatches=376 log_steps=0 deposits(bin)=105
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1357 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=21 B=15 (OBS t=2000) I=100.0
t=3600 20% T=19 P=17 B=22 (OBS t=3509) I=100.0
t=5400 30% T=18 P=16 B=27 (OBS t=5532) I=100.0
t=7200 40% T=23 P=16 B=24 (OBS t=7011) I=100.0
t=9000 50% T=31 P=8 B=29 (OBS t=9013) I=100.0
t=10800 60% T=24 P=11 B=25 (OBS t=11026) I=100.0
t=12600 70% T=16 P=14 B=21 (OBS t=12535) I=100.0
t=14400 80% T=14 P=9 B=25 (OBS t=14506) I=100.0
t=16200 90% T=19 P=6 B=29 (OBS t=16034) I=100.0
t=18000 100% T=15 P=5 B=27 (OBS t=18015) I=62.0
t=16708 integrity first < 100 (99.90)
t=17087 integrity floor 62.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1206 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 349t in 4 spans
t=1206-2494 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 251t in 4 spans
t=2494-3790 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 480t in 4 spans
t=3790-5085 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 353t in 4 spans
t=5085-6485 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 397t in 4 spans
t=6485-7774 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 371t in 4 spans
t=7774-9076 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 423t in 4 spans
t=9076-10699 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 497t in 4 spans
t=10699-12280 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 433t in 4 spans
t=12280-13455 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 312t in 4 spans
t=13455-14526 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 333t in 4 spans
t=14526-15706 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 281t in 4 spans
t=15706-16737 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 213t in 3 spans
t=16737-18002 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x3 | idle 96t in 1 spans
t=0-18000 A0 SUMMARY cycles=14 gathers/trip={3: 1, 4: 13} zone_lanes={'T': 8, 'B/T': 27, 'P': 20} mean_cycle=1284t idle=4789t (26.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=40-1271 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 386t in 4 spans
t=1271-2574 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 297t in 4 spans
t=2574-3829 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 428t in 4 spans
t=3829-5190 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 353t in 4 spans
t=5190-6394 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 342t in 4 spans
t=6394-7692 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 375t in 4 spans
t=7692-9105 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 368t in 4 spans
t=9105-10737 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 503t in 4 spans
t=10737-12311 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 439t in 4 spans
t=12311-13726 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 297t in 4 spans
t=13726-14816 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 290t in 4 spans
t=14816-15936 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 288t in 3 spans
t=15936-17559 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 361t in 3 spans
t=17559-18002 A1.C14 Z0>Z1 229t | gather x3 Z1(B/T)x3
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={3: 1, 4: 13} zone_lanes={'P': 32, 'B/T': 23} mean_cycle=1283t idle=4727t (26.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=16708-17087 E.1 integrity 100.0->62.0 (declining)
t=18002 E.2 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=27 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=26 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=27 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=22 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=23 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=29 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=25 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
