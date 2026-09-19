## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k16/s15_a1 controller=dp_replay condition=dp_replay_E180S150_k16 config=econ_m180_s150_1x arm=k16 K=16 jitter_cv=0.5 seed=15
t=0-18000 outcome=win survival=18000/18000 realized_gap=33.85 cv=1.39 dispatches=518 log_steps=0 deposits(bin)=148
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1571 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=23 P=27 B=16 (OBS t=2000) I=100.0
t=3600 20% T=21 P=22 B=27 (OBS t=3504) I=100.0
t=5400 30% T=20 P=36 B=23 (OBS t=5514) I=100.0
t=7200 40% T=34 P=19 B=32 (OBS t=7016) I=100.0
t=9000 50% T=40 P=21 B=26 (OBS t=9011) I=100.0
t=10800 60% T=27 P=31 B=20 (OBS t=11003) I=100.0
t=12600 70% T=29 P=27 B=23 (OBS t=12506) I=100.0
t=14400 80% T=24 P=22 B=19 (OBS t=14503) I=100.0
t=16200 90% T=17 P=20 B=22 (OBS t=16007) I=100.0
t=18000 100% T=21 P=18 B=16 (OBS t=18005) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-682 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 82t in 2 spans
t=682-1610 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 123t in 3 spans
t=1610-2551 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 109t in 3 spans
t=2551-3382 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 171t in 4 spans
t=3382-4346 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 122t in 3 spans
t=4346-5048 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 64t in 2 spans
t=5048-5978 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 117t in 3 spans
t=5978-6895 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 128t in 3 spans
t=6895-7632 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 139t in 3 spans
t=7632-8470 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 159t in 3 spans
t=8470-9624 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 140t in 3 spans
t=9624-10852 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 194t in 4 spans
t=10852-11824 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 147t in 4 spans
t=11824-12844 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 130t in 3 spans
t=12844-14009 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 121t in 2 spans
t=14009-15212 A0.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 146t in 2 spans
t=15212-16209 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 146t in 3 spans
t=16209-18005 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 108t in 2 spans
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'T': 12, 'B/T': 32, 'P': 28} mean_cycle=999t idle=2346t (13.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=38-828 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 88t in 2 spans
t=828-1578 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 130t in 4 spans
t=1578-2518 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 124t in 3 spans
t=2518-3262 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 117t in 3 spans
t=3262-4039 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 170t in 4 spans
t=4039-4781 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 69t in 2 spans
t=4781-5674 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 71t in 2 spans
t=5674-6609 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 98t in 2 spans
t=6609-7420 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 135t in 4 spans
t=7420-8380 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 131t in 3 spans
t=8380-9535 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 152t in 2 spans
t=9535-10756 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 166t in 3 spans
t=10756-11655 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 56t in 2 spans
t=11655-12419 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 109t in 3 spans
t=12419-13587 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 173t in 3 spans
t=13587-14746 A1.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 174t in 3 spans
t=14746-15680 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 119t in 3 spans
t=15680-16439 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 88t in 2 spans
t=16439-18005 A1.C19 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 33t in 1 spans
t=0-18000 A1 SUMMARY cycles=19 gathers/trip={4: 19} zone_lanes={'P': 48, 'B/T': 24, 'T': 4} mean_cycle=946t idle=2203t (12.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18005 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=42 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=45 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=44 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=42 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=39 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=29 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=37 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=30 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=40 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=22 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
