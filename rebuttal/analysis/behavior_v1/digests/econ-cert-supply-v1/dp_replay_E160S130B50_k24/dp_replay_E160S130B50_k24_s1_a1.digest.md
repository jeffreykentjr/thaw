## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E160S130B50_k24/s1_a1 controller=dp_replay condition=dp_replay_E160S130B50_k24 config=econ_m160_s130_b50_1x arm=k24 K=24 jitter_cv=0.5 seed=1
t=0-18000 outcome=win survival=18000/18000 realized_gap=39.43 cv=1.17 dispatches=457 log_steps=0 deposits(bin)=129
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.006 P:25/50@0.009840000000000002 B:20/50@0.0027600000000000003
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1483 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=24 P=17 B=22 (OBS t=2025) I=100.0
t=3600 20% T=18 P=26 B=18 (OBS t=3508) I=100.0
t=5400 30% T=27 P=19 B=21 (OBS t=5520) I=100.0
t=7200 40% T=21 P=28 B=19 (OBS t=7003) I=100.0
t=9000 50% T=30 P=8 B=27 (OBS t=9008) I=100.0
t=10800 60% T=18 P=24 B=22 (OBS t=11035) I=100.0
t=12600 70% T=21 P=18 B=17 (OBS t=12507) I=100.0
t=14400 80% T=17 P=18 B=22 (OBS t=14508) I=100.0
t=16200 90% T=17 P=18 B=18 (OBS t=16002) I=100.0
t=18000 100% T=23 P=10 B=16 (OBS t=18004) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-906 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 283t in 4 spans
t=906-2015 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 204t in 3 spans
t=2015-2863 A0.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 151t in 3 spans
t=2863-3964 A0.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 276t in 4 spans
t=3964-5062 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 242t in 4 spans
t=5062-6080 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 306t in 4 spans
t=6080-7316 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 311t in 4 spans
t=7316-8450 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 259t in 4 spans
t=8450-9278 A0.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 93t in 2 spans
t=9278-10433 A0.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 159t in 3 spans
t=10433-11606 A0.C11 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 258t in 4 spans
t=11606-12912 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 206t in 3 spans
t=12912-13657 A0.C13 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 80t in 2 spans
t=13657-14795 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 207t in 3 spans
t=14795-16075 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 148t in 3 spans
t=16075-16985 A0.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 56t in 1 spans
t=16985-18003 A0.C17 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x2 | idle 33t in 1 spans
t=0-18000 A0 SUMMARY cycles=17 gathers/trip={4: 17} zone_lanes={'T': 8, 'B/T': 32, 'P': 28} mean_cycle=1058t idle=3272t (18.2%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=60-998 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 275t in 4 spans
t=998-1886 A1.C2 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 250t in 4 spans
t=1886-2723 A1.C3 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 162t in 3 spans
t=2723-3823 A1.C4 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 264t in 4 spans
t=3823-5036 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 511t in 3 spans (long: t=4580-5017)
t=5036-6065 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 329t in 4 spans
t=6065-7277 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 317t in 4 spans
t=7277-8449 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 290t in 4 spans
t=8449-9620 A1.C9 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 193t in 4 spans
t=9620-10913 A1.C10 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 229t in 4 spans
t=10913-12332 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 267t in 4 spans
t=12332-13391 A1.C12 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 132t in 3 spans
t=13391-14263 A1.C13 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 199t in 3 spans
t=14263-15551 A1.C14 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 209t in 4 spans
t=15551-16798 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 135t in 3 spans
t=16798-18003 A1.C16 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 171t in 3 spans
t=0-18000 A1 SUMMARY cycles=16 gathers/trip={4: 16} zone_lanes={'P': 40, 'T': 4, 'B/T': 20} mean_cycle=1121t idle=3973t (22.1%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18003 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=38 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=38 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=35 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=28 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=33 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=32 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=25 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=38 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=30 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=31 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
