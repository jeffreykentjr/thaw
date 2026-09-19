## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k16/s16_a1 controller=dp_replay condition=dp_replay_E133_k16 config=econ_m133_1x arm=k16 K=16 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=43.59 cv=2.27 dispatches=403 log_steps=0 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1404 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2012) I=100.0
t=3600 20% T=20 P=32 B=22 (OBS t=3500) I=100.0
t=5400 30% T=30 P=28 B=27 (OBS t=5501) I=100.0
t=7200 40% T=44 P=27 B=34 (OBS t=7021) I=100.0
t=9000 50% T=34 P=27 B=29 (OBS t=9003) I=100.0
t=10800 60% T=30 P=35 B=33 (OBS t=11000) I=100.0
t=12600 70% T=36 P=34 B=29 (OBS t=12501) I=100.0
t=14400 80% T=32 P=32 B=35 (OBS t=14502) I=100.0
t=16200 90% T=25 P=22 B=31 (OBS t=16018) I=100.0
t=18000 100% T=23 P=16 B=29 (OBS t=18005) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-812 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 185t in 4 spans
t=812-1801 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 133t in 3 spans
t=1801-3246 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 797t in 3 spans (long: t=2497-3227)
t=3246-4204 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 107t in 3 spans
t=4204-5148 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 100t in 3 spans
t=5148-6093 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 136t in 3 spans
t=6093-6910 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 140t in 4 spans
t=6910-8088 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 172t in 3 spans
t=8088-9259 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 151t in 3 spans
t=9259-10439 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 387t in 2 spans (long: t=10066-10420)
t=10439-11538 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 547t in 3 spans (long: t=11031-11519)
t=11538-12493 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 118t in 3 spans
t=12493-13377 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 88t in 2 spans
t=13377-16016 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1670t in 4 spans (long: t=14477-15997)
t=16016-18002 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 111t in 3 spans
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 8, 'B/T': 27, 'P': 24} mean_cycle=1199t idle=4842t (26.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=31-844 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 174t in 4 spans
t=844-1813 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 131t in 3 spans
t=1813-3274 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 814t in 4 spans (long: t=2538-3255)
t=3274-4227 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 98t in 2 spans
t=4227-5047 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 141t in 3 spans
t=5047-5996 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 115t in 2 spans
t=5996-6996 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 135t in 4 spans
t=6996-8182 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 165t in 4 spans
t=8182-9349 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 148t in 3 spans
t=9349-11529 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1152t in 2 spans (long: t=10405-11510)
t=11529-12424 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 182t in 1 spans
t=12424-13335 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 65t in 2 spans
t=13335-16676 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 2352t in 4 spans (long: t=14428-16657)
t=16676-18002 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 31t in 1 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 24} mean_cycle=1284t idle=5703t (31.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=42 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=39 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=36 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=31 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=33 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=26 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=35 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=2 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=19 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
