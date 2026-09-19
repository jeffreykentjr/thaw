## H. HEADER
t=0-17708 unit_id=econ-cert-v1/dp_replay_E133_k32/s28_a1 controller=dp_replay condition=dp_replay_E133_k32 config=econ_m133_1x arm=k32 K=32 jitter_cv=0.5 seed=28
t=0-17708 outcome=loss survival=17708/18000 realized_gap=49.79 cv=1.13 dispatches=355 log_steps=0 deposits(bin)=99
t=0-17708 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-17708 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-17708 digest_version=1.1 est_tokens=1331 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=18 P=21 B=15 (OBS t=2010) I=100.0
t=3600 20% T=19 P=14 B=22 (OBS t=3505) I=100.0
t=5400 30% T=18 P=16 B=27 (OBS t=5513) I=100.0
t=7200 40% T=23 P=15 B=24 (OBS t=7029) I=100.0
t=9000 50% T=25 P=5 B=29 (OBS t=9022) I=100.0
t=10800 60% T=24 P=10 B=25 (OBS t=11012) I=78.8
t=12600 70% T=16 P=12 B=21 (OBS t=12533) I=78.8
t=14400 80% T=6 P=8 B=25 (OBS t=14516) I=78.8
t=16200 90% T=10 P=7 B=21 (OBS t=16015) I=78.8
t=10367 integrity first < 100 (99.90)
t=17708 integrity floor 0.00
t=17708 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-1212 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 453t in 4 spans
t=1212-2564 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 360t in 3 spans
t=2564-3851 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 473t in 4 spans
t=3851-5328 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 476t in 4 spans
t=5328-6613 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 342t in 4 spans
t=6613-7952 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 374t in 4 spans
t=7952-9416 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 543t in 4 spans
t=9416-11002 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 322t in 4 spans
t=11002-12566 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 380t in 4 spans
t=12566-13716 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 214t in 4 spans
t=13716-15014 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 454t in 4 spans
t=15014-16233 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 302t in 4 spans
t=16233-17585 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 250t in 3 spans
t=17585-17712 A0.C14 Z0>? ?t | ABORTED no gather
t=0-17708 A0 SUMMARY cycles=14 gathers/trip={0: 1, 3: 1, 4: 12} zone_lanes={'T': 8, 'B/T': 27, 'P': 16} mean_cycle=1264t idle=4943t (27.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=59-1280 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 432t in 4 spans
t=1280-2593 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 343t in 3 spans
t=2593-3872 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 438t in 4 spans
t=3872-5403 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 509t in 4 spans
t=5403-6581 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 362t in 4 spans
t=6581-7878 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 294t in 3 spans
t=7878-9440 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 533t in 4 spans
t=9440-11058 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 354t in 4 spans
t=11058-12600 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 384t in 4 spans
t=12600-14141 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 360t in 4 spans
t=14141-15403 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 244t in 4 spans
t=15403-16662 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 213t in 3 spans
t=16662-17712 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x1
t=0-17708 A1 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'P': 32, 'B/T': 20} mean_cycle=1358t idle=4505t (25.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=10367-10578 E.1 integrity 100.0->78.8 (declining)
t=16920-17708 E.2 integrity 78.8->0.0 (declining)
t=17712 E.3 end of metrics log outcome=loss
t=17708 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=25 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=24 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=21 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=26 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=28 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=20 | per-agent 
t=0-17708 no critical-lane priority flips
t=0-17708 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
