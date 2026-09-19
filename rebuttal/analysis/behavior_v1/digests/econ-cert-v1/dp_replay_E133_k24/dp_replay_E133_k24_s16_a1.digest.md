## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k24/s16_a1 controller=dp_replay condition=dp_replay_E133_k24 config=econ_m133_1x arm=k24 K=24 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=43.93 cv=1.47 dispatches=403 log_steps=0 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1390 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=20 B=23 (OBS t=2021) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3502) I=100.0
t=5400 30% T=27 P=28 B=27 (OBS t=5513) I=100.0
t=7200 40% T=35 P=15 B=32 (OBS t=7022) I=100.0
t=9000 50% T=34 P=27 B=29 (OBS t=9010) I=100.0
t=10800 60% T=24 P=27 B=25 (OBS t=11022) I=100.0
t=12600 70% T=24 P=34 B=29 (OBS t=12509) I=100.0
t=14400 80% T=32 P=20 B=35 (OBS t=14538) I=100.0
t=16200 90% T=25 P=22 B=31 (OBS t=16000) I=100.0
t=18000 100% T=23 P=16 B=29 (OBS t=18003) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-936 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 244t in 4 spans
t=936-1955 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 198t in 4 spans
t=1955-3251 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 599t in 3 spans (long: t=2815-3232)
t=3251-4410 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 297t in 4 spans
t=4410-5624 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 281t in 4 spans
t=5624-6567 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 122t in 2 spans
t=6567-7547 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 284t in 4 spans
t=7547-8871 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 269t in 4 spans
t=8871-10283 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 301t in 4 spans
t=10283-11366 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 233t in 4 spans
t=11366-12204 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 207t in 3 spans
t=12204-13181 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 141t in 3 spans
t=13181-14170 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 199t in 3 spans
t=14170-16020 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 755t in 4 spans (long: t=15337-16001)
t=16020-18001 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 130t in 3 spans
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 8, 'B/T': 27, 'P': 24} mean_cycle=1199t idle=4260t (23.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=36-1022 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 215t in 3 spans
t=1022-2042 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 168t in 2 spans
t=2042-3257 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 550t in 4 spans (long: t=2869-3238)
t=3257-4449 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 326t in 4 spans
t=4449-5468 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 244t in 4 spans
t=5468-6403 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 126t in 3 spans
t=6403-7475 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 228t in 4 spans
t=7475-8819 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 283t in 4 spans
t=8819-10257 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 289t in 4 spans
t=10257-11539 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 234t in 4 spans
t=11539-12455 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 267t in 3 spans
t=12455-13462 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 222t in 4 spans
t=13462-16683 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 2100t in 4 spans (long: t=14742-16664)
t=16683-18001 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 124t in 2 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 24} mean_cycle=1283t idle=5376t (29.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=36 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=31 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=31 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=36 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=28 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=34 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=28 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=14 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=19 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
