## H. HEADER
t=0-18000 unit_id=behavior-heuristic-ref-v1/dp_replay_E133B50_k1/s3_a1 controller=dp_replay condition=dp_replay_E133B50_k1 config=econ_m133_b50_1x arm=k1 K=None jitter_cv=0.0 seed=3
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1380 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2000) I=100.0
t=3600 20% T=20 P=32 B=22 (OBS t=3500) I=100.0
t=5400 30% T=37 P=28 B=27 (OBS t=5500) I=100.0
t=7200 40% T=47 P=28 B=24 (OBS t=7000) I=100.0
t=9000 50% T=40 P=35 B=25 (OBS t=9000) I=100.0
t=10800 60% T=30 P=27 B=29 (OBS t=11000) I=100.0
t=12600 70% T=33 P=26 B=27 (OBS t=12500) I=100.0
t=14400 80% T=29 P=34 B=23 (OBS t=14500) I=100.0
t=16200 90% T=28 P=22 B=23 (OBS t=16000) I=100.0
t=18000 100% T=18 P=17 B=19 (OBS t=18002) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-677 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 144t in 1 spans
t=677-1578 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=1578-3235 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1085t in 1 spans (long: t=2131-3216)
t=3235-4136 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=4136-4794 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 86t in 1 spans
t=4794-5697 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 172t in 1 spans
t=5697-6600 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 173t in 1 spans
t=6600-7795 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 465t in 1 spans (long: t=7311-7776)
t=7795-9991 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1264t in 1 spans (long: t=8708-9972)
t=9991-11187 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 466t in 1 spans (long: t=10702-11168)
t=11187-11844 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 145t in 1 spans
t=11844-13040 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 466t in 1 spans (long: t=12555-13021)
t=13040-18002 A0.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=4808t (26.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=22-678 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 84t in 1 spans
t=678-1579 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 170t in 1 spans
t=1579-3236 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1084t in 1 spans (long: t=2133-3217)
t=3236-4793 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 826t in 1 spans (long: t=3948-4774)
t=4793-5696 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 173t in 1 spans
t=5696-6599 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 331t in 1 spans (long: t=6249-6580)
t=6599-7796 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 265t in 1 spans (long: t=7512-7777)
t=7796-9992 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1263t in 1 spans (long: t=8710-9973)
t=9992-11188 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=10905-11169)
t=11188-11845 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 85t in 1 spans
t=11845-13041 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=12758-13022)
t=13041-15236 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1262t in 1 spans (long: t=13955-15217)
t=15236-16932 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 966t in 1 spans (long: t=15947-16913)
t=16932-18002 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1284t idle=7037t (39.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=50 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=22 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=39 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=27 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=17 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=39 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=24 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=10 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=10 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
