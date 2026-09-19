## H. HEADER
t=0-18000 unit_id=corrected-phase12-scripted-1x-v1/dp_replay_L1_k1/s16_a1 controller=dp_replay condition=dp_replay_L1_k1 config=level1_1x arm=k1 K=None jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=? cv=? dispatches=0 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1385 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=21 P=21 B=33 (OBS t=2000) I=100.0
t=3600 20% T=27 P=36 B=30 (OBS t=3500) I=100.0
t=5400 30% T=19 P=29 B=27 (OBS t=5500) I=100.0
t=7200 40% T=38 P=29 B=24 (OBS t=7000) I=100.0
t=9000 50% T=39 P=29 B=30 (OBS t=9000) I=100.0
t=10800 60% T=32 P=29 B=27 (OBS t=11000) I=100.0
t=12600 70% T=26 P=29 B=32 (OBS t=12500) I=100.0
t=14400 80% T=27 P=29 B=29 (OBS t=14500) I=100.0
t=16200 90% T=33 P=25 B=30 (OBS t=16000) I=100.0
t=18000 100% T=40 P=20 B=29 (OBS t=18004) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-677 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 144t in 1 spans
t=677-1575 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 168t in 1 spans
t=1575-2979 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 674t in 1 spans (long: t=2286-2960)
t=2979-5136 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1584t in 1 spans (long: t=3533-5117)
t=5136-6695 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 828t in 1 spans (long: t=5848-6676)
t=6695-7891 A0.C6 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 264t in 1 spans (long: t=7608-7872)
t=7891-8792 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=8792-10988 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1264t in 1 spans (long: t=9705-10969)
t=10988-12387 A0.C9 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 669t in 1 spans (long: t=11699-12368)
t=12387-13582 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 262t in 1 spans (long: t=13301-13563)
t=13582-14164 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 70t in 1 spans
t=14164-15359 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 465t in 1 spans (long: t=14875-15340)
t=15359-18000 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=6563t (36.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=22-678 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 84t in 1 spans
t=678-1576 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 167t in 1 spans
t=1576-2978 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 830t in 1 spans (long: t=2129-2959)
t=2978-5135 A1.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1585t in 1 spans (long: t=3531-5116)
t=5135-6038 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 173t in 1 spans
t=6038-6696 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 86t in 1 spans
t=6696-7892 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 263t in 1 spans (long: t=7610-7873)
t=7892-8793 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 170t in 1 spans
t=8793-10989 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1263t in 1 spans (long: t=9707-10970)
t=10989-12386 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 825t in 1 spans (long: t=11542-12367)
t=12386-14163 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 845t in 1 spans (long: t=13299-14144)
t=14163-15360 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 265t in 1 spans (long: t=15076-15341)
t=15360-16262 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 1 spans
t=16262-18000 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1284t idle=6727t (37.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18000 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=46 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=34 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=4 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=38 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=30 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=18 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=22 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=30 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=38 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=10 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
