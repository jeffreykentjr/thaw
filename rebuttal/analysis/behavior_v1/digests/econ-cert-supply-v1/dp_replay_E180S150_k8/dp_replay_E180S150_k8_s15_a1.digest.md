## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k8/s15_a1 controller=dp_replay condition=dp_replay_E180S150_k8 config=econ_m180_s150_1x arm=k8 K=8 jitter_cv=0.5 seed=15
t=0-18000 outcome=win survival=18000/18000 realized_gap=33.25 cv=1.92 dispatches=518 log_steps=0 deposits(bin)=148
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1561 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=23 P=27 B=16 (OBS t=2000) I=100.0
t=3600 20% T=21 P=22 B=27 (OBS t=3511) I=100.0
t=5400 30% T=29 P=36 B=29 (OBS t=5503) I=100.0
t=7200 40% T=38 P=22 B=32 (OBS t=7004) I=100.0
t=9000 50% T=40 P=26 B=26 (OBS t=9005) I=100.0
t=10800 60% T=27 P=30 B=20 (OBS t=11003) I=100.0
t=12600 70% T=38 P=26 B=25 (OBS t=12509) I=100.0
t=14400 80% T=24 P=35 B=19 (OBS t=14500) I=100.0
t=16200 90% T=26 P=19 B=22 (OBS t=16005) I=100.0
t=18000 100% T=21 P=17 B=16 (OBS t=18003) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-680 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 95t in 1 spans
t=680-1591 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 144t in 2 spans
t=1591-2501 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 115t in 1 spans
t=2501-3163 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=3163-4046 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 123t in 1 spans
t=4046-4709 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=4709-5608 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 86t in 1 spans
t=5608-6508 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 96t in 1 spans
t=6508-7168 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 94t in 1 spans
t=7168-8066 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 277t in 1 spans (long: t=7770-8047)
t=8066-9258 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 202t in 2 spans
t=9258-10457 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 193t in 1 spans
t=10457-11361 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 111t in 1 spans
t=11361-12268 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 136t in 1 spans
t=12268-13462 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 177t in 1 spans
t=13462-14653 A0.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 209t in 2 spans
t=14653-16213 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 791t in 3 spans (long: t=15460-16194)
t=16213-18002 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'T': 12, 'B/T': 32, 'P': 28} mean_cycle=999t idle=2849t (15.8%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=30-691 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 31t in 1 spans
t=691-1588 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 281t in 1 spans (long: t=1288-1569)
t=1588-2489 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 114t in 1 spans
t=2489-3136 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 86t in 2 spans
t=3136-4040 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 292t in 1 spans (long: t=3729-4021)
t=4040-4695 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=4695-5596 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 90t in 1 spans
t=5596-6501 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 118t in 1 spans
t=6501-7173 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 27t in 1 spans
t=7173-8069 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 89t in 1 spans
t=8069-9265 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 199t in 2 spans
t=9265-10461 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 205t in 2 spans
t=10461-11365 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 122t in 2 spans
t=11365-12259 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 261t in 1 spans (long: t=11979-12240)
t=12259-13461 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 194t in 1 spans
t=13461-14647 A1.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 213t in 2 spans
t=14647-15550 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 90t in 1 spans
t=15550-16218 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=16218-18002 A1.C19 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4
t=0-18000 A1 SUMMARY cycles=19 gathers/trip={4: 19} zone_lanes={'P': 48, 'B/T': 24, 'T': 4} mean_cycle=946t idle=2412t (13.4%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18002 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=42 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=51 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=43 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=46 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=35 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=35 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=30 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=36 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=34 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=18 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
