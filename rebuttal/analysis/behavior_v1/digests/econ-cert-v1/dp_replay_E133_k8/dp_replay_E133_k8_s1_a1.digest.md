## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k8/s1_a1 controller=dp_replay condition=dp_replay_E133_k8 config=econ_m133_1x arm=k8 K=8 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=43.34 cv=2.72 dispatches=403 log_steps=0 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1396 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2006) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3503) I=100.0
t=5400 30% T=30 P=28 B=27 (OBS t=5501) I=100.0
t=7200 40% T=44 P=28 B=34 (OBS t=7001) I=100.0
t=9000 50% T=34 P=39 B=29 (OBS t=9010) I=100.0
t=10800 60% T=32 P=35 B=33 (OBS t=11003) I=100.0
t=12600 70% T=36 P=34 B=29 (OBS t=12509) I=100.0
t=14400 80% T=33 P=34 B=35 (OBS t=14500) I=100.0
t=16200 90% T=25 P=22 B=31 (OBS t=16000) I=100.0
t=18000 100% T=23 P=16 B=29 (OBS t=18001) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-678 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 74t in 1 spans
t=678-1582 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 81t in 1 spans
t=1582-3239 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1031t in 1 spans (long: t=2189-3220)
t=3239-4143 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 113t in 1 spans
t=4143-5049 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 130t in 2 spans
t=5049-5950 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 105t in 2 spans
t=5950-6854 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 285t in 1 spans (long: t=6550-6835)
t=6854-8042 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 197t in 1 spans
t=8042-9236 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 208t in 1 spans
t=9236-10435 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 419t in 2 spans (long: t=10024-10416)
t=10435-11533 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 530t in 1 spans (long: t=10984-11514)
t=11533-12427 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 100t in 1 spans
t=12427-13316 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 162t in 1 spans
t=13316-16020 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1719t in 1 spans (long: t=14282-16001)
t=16020-18001 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 8, 'B/T': 27, 'P': 24} mean_cycle=1199t idle=5154t (28.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=34-690 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=690-1585 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 84t in 2 spans
t=1585-3249 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1021t in 1 spans (long: t=2209-3230)
t=3249-4155 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 104t in 1 spans
t=4155-5043 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 269t in 1 spans (long: t=4755-5024)
t=5043-5944 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 104t in 1 spans
t=5944-6855 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 124t in 1 spans
t=6855-8048 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 167t in 1 spans
t=8048-9247 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 206t in 1 spans
t=9247-11524 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1313t in 3 spans (long: t=10244-11505)
t=11524-12416 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 239t in 1 spans
t=12416-13321 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 135t in 2 spans
t=13321-16668 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 2374t in 3 spans (long: t=14331-16649)
t=16668-18001 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 24} mean_cycle=1283t idle=6140t (34.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=47 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=40 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=38 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=26 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=26 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=36 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=1 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
