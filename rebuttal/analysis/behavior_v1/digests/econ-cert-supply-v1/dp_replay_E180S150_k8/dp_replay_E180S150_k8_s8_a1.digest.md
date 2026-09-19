## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k8/s8_a1 controller=dp_replay condition=dp_replay_E180S150_k8 config=econ_m180_s150_1x arm=k8 K=8 jitter_cv=0.5 seed=8
t=0-18000 outcome=win survival=18000/18000 realized_gap=33.29 cv=1.92 dispatches=518 log_steps=0 deposits(bin)=148
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1566 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=23 P=27 B=16 (OBS t=2006) I=100.0
t=3600 20% T=21 P=22 B=27 (OBS t=3501) I=100.0
t=5400 30% T=29 P=36 B=29 (OBS t=5503) I=100.0
t=7200 40% T=36 P=22 B=32 (OBS t=7002) I=100.0
t=9000 50% T=40 P=30 B=26 (OBS t=9006) I=100.0
t=10800 60% T=27 P=30 B=20 (OBS t=11001) I=100.0
t=12600 70% T=38 P=26 B=25 (OBS t=12502) I=100.0
t=14400 80% T=24 P=35 B=19 (OBS t=14505) I=100.0
t=16200 90% T=26 P=19 B=22 (OBS t=16003) I=100.0
t=18000 100% T=21 P=17 B=16 (OBS t=18006) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-681 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 76t in 1 spans
t=681-1585 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 102t in 1 spans
t=1585-2492 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 75t in 1 spans
t=2492-3147 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=3147-4050 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 126t in 1 spans
t=4050-4716 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 28t in 1 spans
t=4716-5607 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 81t in 1 spans
t=5607-6509 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 144t in 3 spans
t=6509-7156 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 74t in 2 spans
t=7156-8064 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 279t in 1 spans (long: t=7766-8045)
t=8064-9258 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 202t in 1 spans
t=9258-10452 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 186t in 1 spans
t=10452-11354 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 85t in 1 spans
t=11354-12270 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 110t in 1 spans
t=12270-13463 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 181t in 1 spans
t=13463-14659 A0.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 193t in 2 spans
t=14659-16209 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 730t in 1 spans (long: t=15460-16190)
t=16209-18002 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'T': 12, 'B/T': 32, 'P': 28} mean_cycle=999t idle=2672t (14.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=30-692 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=692-1582 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 246t in 1 spans
t=1582-2486 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 93t in 1 spans
t=2486-3134 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 56t in 1 spans
t=3134-4037 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 251t in 1 spans (long: t=3767-4018)
t=4037-4693 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 38t in 1 spans
t=4693-5600 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 121t in 2 spans
t=5600-6499 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 99t in 1 spans
t=6499-7164 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 25t in 1 spans
t=7164-8077 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 123t in 1 spans
t=8077-9263 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 209t in 2 spans
t=9263-10460 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 184t in 1 spans
t=10460-11362 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 122t in 3 spans
t=11362-12265 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 287t in 2 spans (long: t=11987-12246)
t=12265-13457 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 193t in 1 spans
t=13457-14649 A1.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 176t in 1 spans
t=14649-15551 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 96t in 1 spans
t=15551-16221 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 26t in 1 spans
t=16221-18002 A1.C19 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4
t=0-18000 A1 SUMMARY cycles=19 gathers/trip={4: 19} zone_lanes={'P': 48, 'B/T': 24, 'T': 4} mean_cycle=946t idle=2345t (13.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=42 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=50 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=43 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=47 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=36 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=32 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=35 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=34 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=19 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
