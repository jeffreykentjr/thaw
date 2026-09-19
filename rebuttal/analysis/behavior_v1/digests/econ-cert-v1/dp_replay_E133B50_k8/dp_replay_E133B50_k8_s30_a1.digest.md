## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133B50_k8/s30_a1 controller=dp_replay condition=dp_replay_E133B50_k8 config=econ_m133_b50_1x arm=k8 K=8 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=46.61 cv=2.67 dispatches=378 log_steps=0 deposits(bin)=108
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1358 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2006) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3510) I=100.0
t=5400 30% T=27 P=28 B=27 (OBS t=5509) I=100.0
t=7200 40% T=47 P=28 B=24 (OBS t=7000) I=100.0
t=9000 50% T=40 P=35 B=25 (OBS t=9005) I=100.0
t=10800 60% T=30 P=25 B=29 (OBS t=11003) I=100.0
t=12600 70% T=30 P=26 B=27 (OBS t=12500) I=100.0
t=14400 80% T=29 P=34 B=23 (OBS t=14509) I=100.0
t=16200 90% T=25 P=22 B=23 (OBS t=16000) I=100.0
t=18000 100% T=18 P=17 B=19 (OBS t=18006) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-688 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 99t in 2 spans
t=688-1582 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 103t in 1 spans
t=1582-3238 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1057t in 2 spans (long: t=2200-3219)
t=3238-4136 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 97t in 1 spans
t=4136-4805 A0.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 40t in 1 spans
t=4805-5711 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 99t in 1 spans
t=5711-6605 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 102t in 1 spans
t=6605-7795 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 376t in 1 spans (long: t=7400-7776)
t=7795-10001 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1221t in 1 spans (long: t=8761-9982)
t=10001-11187 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 388t in 1 spans (long: t=10780-11168)
t=11187-11849 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 75t in 1 spans
t=11849-13045 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 411t in 1 spans (long: t=12615-13026)
t=13045-18001 A0.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=13 gathers/trip={4: 13} zone_lanes={'T': 8, 'B/T': 28, 'P': 16} mean_cycle=1383t idle=4068t (22.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=26-699 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 65t in 2 spans
t=699-1589 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 113t in 2 spans
t=1589-3239 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1026t in 2 spans (long: t=2227-3220)
t=3239-4798 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 739t in 2 spans (long: t=4083-4779)
t=4798-5704 A1.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 121t in 1 spans
t=5704-6601 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 276t in 2 spans
t=6601-7799 A1.C7 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 199t in 1 spans
t=7799-10008 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1197t in 1 spans (long: t=8792-9989)
t=10008-11198 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 202t in 2 spans
t=11198-11862 A1.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 25t in 1 spans
t=11862-13046 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 180t in 1 spans
t=13046-15240 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1191t in 1 spans (long: t=14030-15221)
t=15240-16937 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 906t in 1 spans (long: t=16012-16918)
t=16937-18001 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 40, 'B/T': 16} mean_cycle=1284t idle=6240t (34.7%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=47 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=30 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=40 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=28 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=16 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=40 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=24 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=10 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=10 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
