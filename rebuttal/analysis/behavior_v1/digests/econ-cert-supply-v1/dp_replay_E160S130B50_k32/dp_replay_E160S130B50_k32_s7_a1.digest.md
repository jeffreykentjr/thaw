## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k32/s7_a1 controller=dp_replay condition=dp_replay_E160S130B50_k32 config=econ_m160_s130_b50_1x arm=k32 K=32 jitter_cv=0.5 seed=7
t=0-18000 outcome=win survival=18000/18000 realized_gap=45.09 cv=1.01 dispatches=400 log_steps=0 deposits(bin)=112
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1442 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=20 P=17 B=16 (OBS t=2007) I=100.0
t=3600 20% T=15 P=26 B=18 (OBS t=3535) I=100.0
t=5400 30% T=27 P=19 B=13 (OBS t=5515) I=100.0
t=7200 40% T=18 P=25 B=17 (OBS t=7011) I=100.0
t=9000 50% T=30 P=8 B=19 (OBS t=9026) I=100.0
t=10800 60% T=18 P=11 B=22 (OBS t=11029) I=71.4
t=12600 70% T=9 P=12 B=17 (OBS t=12537) I=71.4
t=14400 80% T=9 P=3 B=14 (OBS t=14516) I=71.4
t=16200 90% T=8 P=8 B=16 (OBS t=16016) I=57.8
t=18000 100% T=5 P=0 B=12 (OBS t=18016) I=17.3
t=9858 integrity first < 100 (99.90)
t=18001 integrity floor 17.20
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-1095 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 318t in 4 spans
t=1095-2307 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 278t in 4 spans
t=2307-3555 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 419t in 4 spans
t=3555-4784 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 326t in 4 spans
t=4784-5890 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 330t in 4 spans
t=5890-7121 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 342t in 4 spans
t=7121-8309 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 252t in 4 spans
t=8309-9409 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 123t in 3 spans
t=9409-10611 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 361t in 4 spans
t=10611-12189 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 408t in 4 spans
t=12189-13408 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 327t in 4 spans
t=13408-14924 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 348t in 4 spans
t=14924-15993 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 319t in 4 spans
t=15993-17404 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 402t in 4 spans
t=17404-18001 A0.C15 Z0>Z3>Z4 150t | gather x4 Z4(P)x4
t=0-18000 A0 SUMMARY cycles=15 gathers/trip={4: 15} zone_lanes={'T': 8, 'B/T': 28, 'P': 24} mean_cycle=1199t idle=4553t (25.3%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=49-1239 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 369t in 4 spans
t=1239-2246 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 300t in 4 spans
t=2246-3403 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 358t in 4 spans
t=3403-4596 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 332t in 4 spans
t=4596-5493 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 204t in 4 spans
t=5493-6603 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 319t in 4 spans
t=6603-7851 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 289t in 4 spans
t=7851-9046 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 286t in 4 spans
t=9046-10630 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 370t in 4 spans
t=10630-12241 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 399t in 4 spans
t=12241-13646 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 359t in 4 spans
t=13646-14835 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 287t in 4 spans
t=14835-15943 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 279t in 4 spans
t=15943-17522 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 412t in 4 spans
t=17522-18001 A1.C15 Z0>Z3>Z4 150t | gather x2 Z4(P)x2
t=0-18000 A1 SUMMARY cycles=15 gathers/trip={2: 1, 4: 14} zone_lanes={'P': 38, 'T': 4, 'B/T': 16} mean_cycle=1197t idle=4592t (25.5%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=9858-10143 E.1 integrity 100.0->71.4 (declining)
t=15428-15563 E.2 integrity 71.4->57.8 (declining)
t=16783-17065 E.3 integrity 57.8->29.5 (declining)
t=17879-18001 E.4 integrity 29.5->17.2 (declining, until end)
t=18001 E.5 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=30 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=33 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=32 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=29 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=26 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=24 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=26 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=26 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
