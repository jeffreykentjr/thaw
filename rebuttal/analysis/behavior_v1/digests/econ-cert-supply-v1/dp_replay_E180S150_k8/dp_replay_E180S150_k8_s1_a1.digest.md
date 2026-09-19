## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k8/s1_a1 controller=dp_replay condition=dp_replay_E180S150_k8 config=econ_m180_s150_1x arm=k8 K=8 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=33.25 cv=1.91 dispatches=518 log_steps=0 deposits(bin)=148
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1561 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=23 P=27 B=16 (OBS t=2006) I=100.0
t=3600 20% T=21 P=22 B=27 (OBS t=3503) I=100.0
t=5400 30% T=32 P=36 B=29 (OBS t=5501) I=100.0
t=7200 40% T=38 P=19 B=32 (OBS t=7001) I=100.0
t=9000 50% T=40 P=28 B=26 (OBS t=9010) I=100.0
t=10800 60% T=27 P=30 B=20 (OBS t=11003) I=100.0
t=12600 70% T=38 P=26 B=25 (OBS t=12509) I=100.0
t=14400 80% T=24 P=35 B=19 (OBS t=14500) I=100.0
t=16200 90% T=26 P=19 B=22 (OBS t=16000) I=100.0
t=18000 100% T=21 P=17 B=16 (OBS t=18001) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-678 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 74t in 1 spans
t=678-1585 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 114t in 1 spans
t=1585-2494 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 117t in 2 spans
t=2494-3141 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 26t in 1 spans
t=3141-4046 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 100t in 1 spans
t=4046-4702 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=4702-5608 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 111t in 1 spans
t=5608-6515 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 81t in 1 spans
t=6515-7164 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 81t in 1 spans
t=7164-8067 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 255t in 1 spans (long: t=7793-8048)
t=8067-9259 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 187t in 1 spans
t=9259-10453 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 237t in 4 spans
t=10453-11356 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 140t in 2 spans
t=11356-12269 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 110t in 1 spans
t=12269-13463 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 205t in 2 spans
t=13463-14656 A0.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 192t in 1 spans
t=14656-16209 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 760t in 1 spans (long: t=15430-16190)
t=16209-18001 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'T': 12, 'B/T': 32, 'P': 28} mean_cycle=999t idle=2790t (15.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=34-690 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=690-1582 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 267t in 1 spans (long: t=1296-1563)
t=1582-2477 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 108t in 2 spans
t=2477-3135 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 115t in 2 spans
t=3135-4045 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 281t in 1 spans (long: t=3745-4026)
t=4045-4693 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=4693-5598 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 110t in 1 spans
t=5598-6510 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 112t in 1 spans
t=6510-7171 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=7171-8080 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 127t in 1 spans
t=8080-9268 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 176t in 1 spans
t=9268-10461 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 218t in 3 spans
t=10461-11363 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 81t in 1 spans
t=11363-12262 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 267t in 1 spans (long: t=11976-12243)
t=12262-13451 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 197t in 1 spans
t=13451-14647 A1.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 208t in 1 spans
t=14647-15551 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 122t in 1 spans
t=15551-16230 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 31t in 1 spans
t=16230-18001 A1.C19 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4
t=0-18000 A1 SUMMARY cycles=19 gathers/trip={4: 19} zone_lanes={'P': 48, 'B/T': 24, 'T': 4} mean_cycle=946t idle=2420t (13.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=42 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=51 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=45 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=44 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=36 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=33 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=31 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=37 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=32 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=19 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
