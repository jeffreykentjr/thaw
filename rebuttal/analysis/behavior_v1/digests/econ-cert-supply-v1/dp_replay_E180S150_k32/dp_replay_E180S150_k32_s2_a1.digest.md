## H. HEADER
t=0-10847 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k32/s2_a1 controller=dp_replay condition=dp_replay_E180S150_k32 config=econ_m180_s150_1x arm=k32 K=32 jitter_cv=0.5 seed=2
t=0-10847 outcome=loss survival=10847/18000 realized_gap=41.69 cv=0.74 dispatches=260 log_steps=0 deposits(bin)=72
t=0-10847 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-10847 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-10847 digest_version=1.1 est_tokens=1065 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=17 P=24 B=16 (OBS t=2001) I=100.0
t=3600 20% T=13 P=10 B=25 (OBS t=3509) I=100.0
t=5400 30% T=8 P=12 B=21 (OBS t=5529) I=100.0
t=7200 40% T=10 P=19 B=16 (OBS t=7028) I=100.0
t=9000 50% T=20 P=0 B=18 (OBS t=9011) I=76.2
t=10800 60% T=12 P=3 B=21 (OBS t=10517) I=4.6
t=8763 integrity first < 100 (99.90)
t=10847 integrity floor 0.00
t=10847 DEATH killing lane (last critical readout): unknown

## T. TRIP/CYCLE TABLE
t=21-941 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 297t in 4 spans
t=941-2158 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 258t in 3 spans
t=2158-3605 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 483t in 4 spans
t=3605-4703 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 311t in 4 spans
t=4703-5989 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 358t in 4 spans
t=5989-6992 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 190t in 3 spans
t=6992-8115 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 264t in 4 spans
t=8115-9692 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 360t in 4 spans
t=9692-10765 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 311t in 4 spans
t=10765-10864 A0.C10 Z0>? ?t | ABORTED no gather
t=0-10847 A0 SUMMARY cycles=10 gathers/trip={0: 1, 4: 9} zone_lanes={'T': 8, 'B/T': 20, 'P': 8} mean_cycle=1084t idle=2832t (26.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=90-1074 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 305t in 4 spans
t=1074-2087 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 323t in 4 spans
t=2087-3447 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 450t in 4 spans
t=3447-4354 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 281t in 4 spans
t=4354-5385 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 236t in 4 spans
t=5385-6601 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 306t in 4 spans
t=6601-7774 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 181t in 4 spans
t=7774-8988 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 224t in 4 spans
t=8988-9998 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 171t in 2 spans
t=9998-10864 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x1
t=0-10847 A1 SUMMARY cycles=10 gathers/trip={4: 10} zone_lanes={'P': 20, 'B/T': 16, 'T': 4} mean_cycle=1077t idle=2547t (23.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=8763-9703 E.1 integrity 100.0->5.9 (declining)
t=10788-10847 E.2 integrity 5.9->0.0 (declining)
t=10864 E.3 end of metrics log outcome=loss
t=10847 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=35 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=27 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=35 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=31 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=0 | per-agent 
t=0-10847 no critical-lane priority flips
t=0-10847 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
