## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/dp_replay_L0_k1/s16_a1 controller=dp_replay condition=dp_replay_L0_k1 config=level0_1x arm=k1 K=None jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=0 deposits(bin)=100
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1333 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=21 P=25 B=33 (OBS t=2000) I=100.0
t=3600 20% T=39 P=39 B=30 (OBS t=3500) I=100.0
t=5400 30% T=31 P=27 B=27 (OBS t=5500) I=100.0
t=7200 40% T=26 P=42 B=24 (OBS t=7000) I=100.0
t=9000 50% T=26 P=30 B=20 (OBS t=9000) I=100.0
t=10800 60% T=31 P=28 B=25 (OBS t=11000) I=100.0
t=12600 70% T=25 P=27 B=30 (OBS t=12500) I=100.0
t=14400 80% T=30 P=23 B=27 (OBS t=14500) I=100.0
t=16200 90% T=24 P=30 B=40 (OBS t=16000) I=100.0
t=18000 100% T=41 P=29 B=37 (OBS t=18008) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-677 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 144t in 1 spans
t=677-1575 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 168t in 1 spans
t=1575-2478 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 173t in 1 spans
t=2478-6135 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 3085t in 1 spans (long: t=3031-6116)
t=6135-9373 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 2666t in 1 spans (long: t=6688-9354)
t=9373-11433 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 1330t in 1 spans (long: t=10084-11414)
t=11433-12629 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 466t in 1 spans (long: t=12144-12610)
t=12629-13825 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 466t in 1 spans (long: t=13340-13806)
t=13825-15021 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=14738-15002)
t=15021-16419 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 668t in 1 spans (long: t=15732-16400)
t=16419-18000 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A0 SUMMARY cycles=11 gathers/trip={4: 11} zone_lanes={'T': 4, 'B/T': 28, 'P': 12} mean_cycle=1634t idle=9430t (52.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=22-678 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 84t in 1 spans
t=678-1576 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 167t in 1 spans
t=1576-2479 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 172t in 1 spans
t=2479-6136 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 3084t in 1 spans (long: t=3033-6117)
t=6136-6792 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 83t in 1 spans
t=6792-9374 A1.C6 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 2070t in 1 spans (long: t=7285-9355)
t=9374-10276 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=10276-11434 A1.C8 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 586t in 1 spans (long: t=10829-11415)
t=11434-12630 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=12347-12611)
t=12630-13826 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=13543-13807)
t=13826-15022 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 263t in 1 spans (long: t=14740-15003)
t=15022-16420 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 667t in 1 spans (long: t=15734-16401)
t=16420-17322 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=17322-18000 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 20, 'T': 4} mean_cycle=1284t idle=8046t (44.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18000 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=42 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=0 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=28 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=2 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=20 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=28 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=30 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
