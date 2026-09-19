## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k24/s10_a1 controller=dp_replay condition=dp_replay_E180S150_k24 config=econ_m180_s150_1x arm=k24 K=24 jitter_cv=0.5 seed=10
t=0-18000 outcome=win survival=18000/18000 realized_gap=37.58 cv=1.09 dispatches=477 log_steps=0 deposits(bin)=133
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1537 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=20 P=27 B=16 (OBS t=2024) I=100.0
t=3600 20% T=17 P=10 B=27 (OBS t=3502) I=100.0
t=5400 30% T=20 P=27 B=21 (OBS t=5514) I=100.0
t=7200 40% T=21 P=19 B=24 (OBS t=7038) I=100.0
t=9000 50% T=28 P=9 B=26 (OBS t=9020) I=100.0
t=10800 60% T=27 P=15 B=20 (OBS t=11027) I=100.0
t=12600 70% T=17 P=14 B=17 (OBS t=12512) I=100.0
t=14400 80% T=24 P=4 B=19 (OBS t=14520) I=100.0
t=16200 90% T=14 P=4 B=14 (OBS t=16013) I=100.0
t=18000 100% T=4 P=0 B=16 (OBS t=18004) I=79.5
t=17796 integrity first < 100 (99.90)
t=18004 integrity floor 79.10
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-907 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 233t in 4 spans
t=907-2080 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 278t in 4 spans
t=2080-2995 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 63t in 2 spans
t=2995-3808 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 90t in 2 spans
t=3808-4882 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 222t in 4 spans
t=4882-5741 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 154t in 3 spans
t=5741-6709 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 110t in 3 spans
t=6709-7834 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 256t in 3 spans
t=7834-8763 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 247t in 4 spans
t=8763-9600 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 126t in 2 spans
t=9600-10835 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 188t in 4 spans
t=10835-12072 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 228t in 4 spans
t=12072-13222 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 200t in 4 spans
t=13222-14358 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 232t in 4 spans
t=14358-15657 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 164t in 2 spans
t=15657-17043 A0.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 232t in 4 spans
t=17043-18004 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x2 | idle 41t in 1 spans
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=3064t (17.0%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=34-1009 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 218t in 3 spans
t=1009-1969 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 214t in 3 spans
t=1969-2836 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 56t in 1 spans
t=2836-3684 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 231t in 4 spans
t=3684-4474 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 131t in 3 spans
t=4474-5433 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 180t in 3 spans
t=5433-6449 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 135t in 3 spans
t=6449-7396 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 193t in 4 spans
t=7396-8292 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 147t in 2 spans
t=8292-9393 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 199t in 4 spans
t=9393-10582 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 216t in 4 spans
t=10582-11736 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 138t in 3 spans
t=11736-12860 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 316t in 4 spans
t=12860-13794 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 230t in 3 spans
t=13794-15085 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 196t in 4 spans
t=15085-16378 A1.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 258t in 4 spans
t=16378-17483 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 234t in 4 spans
t=17483-18004 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 ?t
t=0-18000 A1 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'P': 44, 'B/T': 24, 'T': 4} mean_cycle=998t idle=3292t (18.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=17796-18004 E.1 integrity 100.0->79.1 (declining, until end)
t=18004 E.2 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=37 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=40 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=39 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=38 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=36 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=31 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=33 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=33 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=27 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=30 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
