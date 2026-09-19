## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133B50_k24/s16_a1 controller=dp_replay condition=dp_replay_E133B50_k24 config=econ_m133_b50_1x arm=k24 K=24 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=47.01 cv=1.54 dispatches=378 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1350 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=20 B=23 (OBS t=2021) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3502) I=100.0
t=5400 30% T=18 P=28 B=27 (OBS t=5513) I=100.0
t=7200 40% T=35 P=27 B=24 (OBS t=7022) I=100.0
t=9000 50% T=40 P=19 B=25 (OBS t=9010) I=100.0
t=10800 60% T=30 P=19 B=23 (OBS t=11022) I=100.0
t=12600 70% T=30 P=26 B=25 (OBS t=12509) I=100.0
t=14400 80% T=29 P=32 B=23 (OBS t=14538) I=100.0
t=16200 90% T=22 P=22 B=21 (OBS t=16000) I=100.0
t=18000 100% T=18 P=17 B=19 (OBS t=18003) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-936 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 244t in 4 spans
t=936-1955 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 198t in 4 spans
t=1955-3251 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 599t in 3 spans (long: t=2815-3232)
t=3251-4410 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 297t in 4 spans
t=4410-5289 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 225t in 4 spans
t=5289-6403 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 192t in 3 spans
t=6403-7547 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 204t in 4 spans
t=7547-8762 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 271t in 4 spans
t=8762-10104 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 177t in 4 spans
t=10104-11311 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 293t in 4 spans
t=11311-12054 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 203t in 4 spans
t=12054-13058 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 151t in 3 spans
t=13058-18002 A0.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 134t in 3 spans
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=3188t (17.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=36-1022 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 215t in 3 spans
t=1022-2042 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 168t in 2 spans
t=2042-3257 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 550t in 4 spans (long: t=2869-3238)
t=3257-4817 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 694t in 4 spans (long: t=4338-4798)
t=4817-5953 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 236t in 4 spans
t=5953-6893 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 224t in 4 spans
t=6893-8159 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 224t in 4 spans
t=8159-10007 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 740t in 4 spans (long: t=9458-9988)
t=10007-11405 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 272t in 4 spans
t=11405-12256 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 222t in 4 spans
t=12256-13462 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 160t in 3 spans
t=13462-15243 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 776t in 4 spans (long: t=14569-15224)
t=15243-16939 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 893t in 4 spans (long: t=16170-16920)
t=16939-18002 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 108t in 2 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1283t idle=5482t (30.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=36 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=31 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=30 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=30 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=25 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=35 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=31 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=12 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=10 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
