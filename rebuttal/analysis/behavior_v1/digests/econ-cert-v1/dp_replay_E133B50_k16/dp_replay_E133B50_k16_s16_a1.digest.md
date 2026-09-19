## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133B50_k16/s16_a1 controller=dp_replay condition=dp_replay_E133B50_k16 config=econ_m133_b50_1x arm=k16 K=16 jitter_cv=0.5 seed=16
t=0-18000 outcome=win survival=18000/18000 realized_gap=46.77 cv=2.14 dispatches=378 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1360 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2012) I=100.0
t=3600 20% T=20 P=32 B=22 (OBS t=3500) I=100.0
t=5400 30% T=21 P=28 B=27 (OBS t=5501) I=100.0
t=7200 40% T=47 P=27 B=24 (OBS t=7021) I=100.0
t=9000 50% T=40 P=35 B=25 (OBS t=9003) I=100.0
t=10800 60% T=30 P=23 B=29 (OBS t=11000) I=100.0
t=12600 70% T=30 P=26 B=25 (OBS t=12501) I=100.0
t=14400 80% T=29 P=34 B=23 (OBS t=14502) I=100.0
t=16200 90% T=22 P=22 B=23 (OBS t=16018) I=100.0
t=18000 100% T=18 P=17 B=19 (OBS t=18005) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-812 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 185t in 4 spans
t=812-1801 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 133t in 3 spans
t=1801-3246 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 797t in 3 spans (long: t=2497-3227)
t=3246-4204 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 107t in 3 spans
t=4204-4917 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 26t in 1 spans
t=4917-5852 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 184t in 4 spans
t=5852-6786 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 103t in 3 spans
t=6786-7803 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 206t in 3 spans
t=7803-9997 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1194t in 4 spans (long: t=8910-9978)
t=9997-11202 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 404t in 3 spans (long: t=10841-11183)
t=11202-11958 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 138t in 3 spans
t=11958-13042 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 266t in 2 spans
t=13042-18005 A0.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 109t in 3 spans
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=3852t (21.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=31-844 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 174t in 4 spans
t=844-1813 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 131t in 3 spans
t=1813-3274 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 814t in 4 spans (long: t=2538-3255)
t=3274-4798 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 689t in 3 spans (long: t=4188-4779)
t=4798-5732 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 4 spans
t=5732-6616 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 252t in 4 spans
t=6616-7826 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 149t in 3 spans
t=7826-10014 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1142t in 3 spans (long: t=8939-9995)
t=10014-11207 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 143t in 1 spans
t=11207-12069 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 197t in 4 spans
t=12069-13216 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 129t in 2 spans
t=13216-15236 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1014t in 4 spans (long: t=14304-15217)
t=15236-16935 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 876t in 2 spans (long: t=16066-16916)
t=16935-18005 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 75t in 2 spans
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1284t idle=5956t (33.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18005 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=42 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=35 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=40 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=28 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=15 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=27 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=10 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=10 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
