## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k16/s15_a1 controller=dp_replay condition=dp_replay_E160S130B50_k16 config=econ_m160_s130_b50_1x arm=k16 K=16 jitter_cv=0.5 seed=15
t=0-18000 outcome=win survival=18000/18000 realized_gap=36.88 cv=1.58 dispatches=462 log_steps=0 deposits(bin)=132
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1509 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=17 B=22 (OBS t=2000) I=100.0
t=3600 20% T=39 P=27 B=18 (OBS t=3504) I=100.0
t=5400 30% T=27 P=19 B=21 (OBS t=5514) I=100.0
t=7200 40% T=30 P=28 B=25 (OBS t=7016) I=100.0
t=9000 50% T=30 P=20 B=27 (OBS t=9011) I=100.0
t=10800 60% T=30 P=25 B=22 (OBS t=11003) I=100.0
t=12600 70% T=25 P=26 B=17 (OBS t=12506) I=100.0
t=14400 80% T=26 P=20 B=22 (OBS t=14503) I=100.0
t=16200 90% T=26 P=27 B=20 (OBS t=16007) I=100.0
t=18000 100% T=23 P=16 B=16 (OBS t=18005) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-682 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 82t in 2 spans
t=682-1644 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 136t in 4 spans
t=1644-2422 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 133t in 3 spans
t=2422-3661 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 378t in 3 spans (long: t=3361-3642)
t=3661-5057 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 570t in 3 spans (long: t=4532-5038)
t=5057-5849 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 164t in 3 spans
t=5849-6895 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 166t in 4 spans
t=6895-7813 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 123t in 4 spans
t=7813-8602 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 160t in 4 spans
t=8602-9757 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 160t in 3 spans
t=9757-10654 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 112t in 3 spans
t=10654-11852 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 186t in 4 spans
t=11852-12641 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 110t in 2 spans
t=12641-13587 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 123t in 4 spans
t=13587-14776 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 185t in 4 spans
t=14776-15945 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 384t in 3 spans (long: t=15614-15926)
t=15945-18005 A0.C17 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 44t in 1 spans
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=3216t (17.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=38-828 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 88t in 2 spans
t=828-1578 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 141t in 3 spans
t=1578-2395 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 142t in 3 spans
t=2395-3638 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 384t in 3 spans (long: t=3337-3619)
t=3638-5048 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 704t in 1 spans (long: t=4325-5029)
t=5048-5834 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 180t in 4 spans
t=5834-6883 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 164t in 3 spans
t=6883-8159 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 471t in 3 spans (long: t=7731-8140)
t=8159-9376 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 135t in 1 spans
t=9376-10554 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 155t in 3 spans
t=10554-11754 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 216t in 3 spans
t=11754-12764 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 167t in 4 spans
t=12764-13547 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 47t in 1 spans
t=13547-14746 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 160t in 3 spans
t=14746-15950 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 194t in 2 spans
t=15950-18005 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 55t in 2 spans
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'P': 40, 'T': 4, 'B/T': 20} mean_cycle=1123t idle=3403t (18.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18005 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=44 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=36 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=32 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=34 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=33 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=33 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=36 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=34 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
