## H. HEADER
t=0-18000 unit_id=econ-cert-v1/dp_replay_E133_k8/s30_a1 controller=dp_replay condition=dp_replay_E133_k8 config=econ_m133_1x arm=k8 K=8 jitter_cv=0.5 seed=30
t=0-18000 outcome=win survival=18000/18000 realized_gap=43.48 cv=2.69 dispatches=403 log_steps=0 deposits(bin)=115
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.004999999999999999 P:25/100@0.0082 B:20/100@0.0023
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1397 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=27 P=21 B=25 (OBS t=2006) I=100.0
t=3600 20% T=19 P=32 B=22 (OBS t=3510) I=100.0
t=5400 30% T=30 P=28 B=27 (OBS t=5509) I=100.0
t=7200 40% T=44 P=28 B=34 (OBS t=7000) I=100.0
t=9000 50% T=34 P=37 B=29 (OBS t=9005) I=100.0
t=10800 60% T=30 P=35 B=33 (OBS t=11003) I=100.0
t=12600 70% T=37 P=34 B=29 (OBS t=12500) I=100.0
t=14400 80% T=32 P=34 B=35 (OBS t=14509) I=100.0
t=16200 90% T=25 P=22 B=31 (OBS t=16000) I=100.0
t=18000 100% T=23 P=16 B=29 (OBS t=18006) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-688 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 99t in 2 spans
t=688-1582 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 103t in 1 spans
t=1582-3238 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1057t in 2 spans (long: t=2200-3219)
t=3238-4136 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 97t in 1 spans
t=4136-5050 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 86t in 1 spans
t=5050-5954 A0.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 94t in 1 spans
t=5954-6846 A0.C7 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 236t in 2 spans
t=6846-8048 A0.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 218t in 1 spans
t=8048-9239 A0.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 195t in 1 spans
t=9239-10432 A0.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 394t in 1 spans (long: t=10019-10413)
t=10432-11522 A0.C11 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 526t in 2 spans (long: t=11004-11503)
t=11522-12427 A0.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 114t in 1 spans
t=12427-13315 A0.C13 Z0>Z1 229t | gather x3 Z1(B/T)x3 | >Z0 124t | process x3 | idle 143t in 1 spans
t=13315-16011 A0.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1691t in 1 spans (long: t=14301-15992)
t=16011-18002 A0.C15 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={3: 1, 4: 14} zone_lanes={'T': 8, 'B/T': 27, 'P': 24} mean_cycle=1199t idle=5053t (28.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=26-699 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 65t in 2 spans
t=699-1589 A1.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 113t in 2 spans
t=1589-3239 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 1026t in 2 spans (long: t=2227-3220)
t=3239-4146 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 87t in 2 spans
t=4146-5042 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 235t in 1 spans
t=5042-5943 A1.C6 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 101t in 1 spans
t=5943-6856 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 109t in 1 spans
t=6856-8049 A1.C8 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 192t in 1 spans
t=8049-9248 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 180t in 1 spans
t=9248-11515 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 1287t in 1 spans (long: t=10209-11496)
t=11515-12417 A1.C11 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 262t in 1 spans (long: t=12136-12398)
t=12417-13316 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 88t in 1 spans
t=13316-16678 A1.C13 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 2384t in 3 spans (long: t=14337-16659)
t=16678-18002 A1.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=0-18000 A1 SUMMARY cycles=14 gathers/trip={4: 14} zone_lanes={'P': 32, 'B/T': 24} mean_cycle=1284t idle=6129t (34.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=47 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=40 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=31 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=36 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=27 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=26 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=36 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=2 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
