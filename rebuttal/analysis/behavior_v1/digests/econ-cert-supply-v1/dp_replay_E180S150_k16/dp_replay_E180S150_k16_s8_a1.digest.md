## H. HEADER
t=0-18000 unit_id=econ-cert-supply-v1/dp_replay_E180S150_k16/s8_a1 controller=dp_replay condition=dp_replay_E180S150_k16 config=econ_m180_s150_1x arm=k16 K=16 jitter_cv=0.5 seed=8
t=0-18000 outcome=win survival=18000/18000 realized_gap=33.94 cv=1.39 dispatches=518 log_steps=0 deposits(bin)=148
t=0-18000 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00675 P:25/100@0.011070000000000002 B:20/100@0.003105
t=0-18000 zone inference: within interact_range 10.0 of a zone center = in zone; buffers only from OBS lines every ~500t and the controller critical= readout
t=0-18000 digest_version=1.1 est_tokens=1558 compressed=none

## M. BUFFER MILESTONES
t=0 0% T=20 P=25 B=20 (OBS t=2) I=100.0
t=1800 10% T=23 P=27 B=16 (OBS t=2019) I=100.0
t=3600 20% T=21 P=22 B=27 (OBS t=3505) I=100.0
t=5400 30% T=20 P=36 B=21 (OBS t=5510) I=100.0
t=7200 40% T=34 P=19 B=32 (OBS t=7001) I=100.0
t=9000 50% T=40 P=21 B=26 (OBS t=9009) I=100.0
t=10800 60% T=27 P=31 B=20 (OBS t=11010) I=100.0
t=12600 70% T=29 P=27 B=23 (OBS t=12507) I=100.0
t=14400 80% T=24 P=22 B=19 (OBS t=14506) I=100.0
t=16200 90% T=20 P=20 B=22 (OBS t=16000) I=100.0
t=18000 100% T=21 P=18 B=16 (OBS t=18010) I=100.0
t=1 integrity floor 100.00
t=18000 horizon reached (win)

## T. TRIP/CYCLE TABLE
t=21-736 A0.C1 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 99t in 3 spans
t=736-1702 A0.C2 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 108t in 3 spans
t=1702-2660 A0.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 82t in 2 spans
t=2660-3505 A0.C4 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 171t in 4 spans
t=3505-4499 A0.C5 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 144t in 3 spans
t=4499-5238 A0.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 93t in 3 spans
t=5238-6100 A0.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4
t=6100-7003 A0.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 68t in 1 spans
t=7003-7703 A0.C9 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 95t in 3 spans
t=7703-8475 A0.C10 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 126t in 3 spans
t=8475-9629 A0.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 122t in 3 spans
t=9629-10818 A0.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 148t in 3 spans
t=10818-11840 A0.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 153t in 3 spans
t=11840-12818 A0.C14 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 89t in 2 spans
t=12818-14000 A0.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 132t in 3 spans
t=14000-15197 A0.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 151t in 3 spans
t=15197-16226 A0.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 210t in 4 spans
t=16226-18001 A0.C18 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 145t in 3 spans
t=0-18000 A0 SUMMARY cycles=18 gathers/trip={4: 18} zone_lanes={'T': 12, 'B/T': 32, 'P': 28} mean_cycle=999t idle=2136t (11.9%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}
t=40-841 A1.C1 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 132t in 3 spans
t=841-1612 A1.C2 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 96t in 2 spans
t=1612-2491 A1.C3 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 50t in 1 spans
t=2491-3191 A1.C4 Z0>Z2 120t | gather x4 Z2(T)x4 | >Z0 119t | process x4 | idle 108t in 3 spans
t=3191-4042 A1.C5 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 148t in 3 spans
t=4042-4904 A1.C6 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 139t in 3 spans
t=4904-5807 A1.C7 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 94t in 3 spans
t=5807-6743 A1.C8 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 151t in 4 spans
t=6743-7473 A1.C9 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 46t in 1 spans
t=7473-8386 A1.C10 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 81t in 2 spans
t=8386-9560 A1.C11 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 155t in 3 spans
t=9560-10738 A1.C12 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 174t in 4 spans
t=10738-11670 A1.C13 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 108t in 3 spans
t=11670-12370 A1.C14 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4 | idle 36t in 1 spans
t=12370-13588 A1.C15 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 174t in 3 spans
t=13588-14753 A1.C16 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 159t in 4 spans
t=14753-15694 A1.C17 Z0>Z1 229t | gather x4 Z1(B/T)x4 | >Z0 124t | process x4 | idle 132t in 4 spans
t=15694-16436 A1.C18 Z0>Z3 150t | gather x4 Z3(P)x4 | >Z0 149t | process x4
t=16436-18001 A1.C19 Z0>Z3>Z4>Z3 150t | gather x4 Z4(P)x4 | >Z0 149t | process x4 | idle 102t in 3 spans
t=0-18000 A1 SUMMARY cycles=19 gathers/trip={4: 19} zone_lanes={'P': 48, 'B/T': 24, 'T': 4} mean_cycle=945t idle=2085t (11.6%; noop-at-Z0 runs >= 25t of loop 500t) log_steps={}

## E. EVENT LOG
t=18001 E.1 end of metrics log outcome=win
t=18000 TERMINAL SEGMENT (last 0 logged steps):

## C. CONTROLLER TURN USE
t=0-1800 log_steps=0 {} bin_action_starts=42 | per-agent 
t=1800-3600 log_steps=0 {} bin_action_starts=45 | per-agent 
t=3600-5400 log_steps=0 {} bin_action_starts=40 | per-agent 
t=5400-7200 log_steps=0 {} bin_action_starts=42 | per-agent 
t=7200-9000 log_steps=0 {} bin_action_starts=43 | per-agent 
t=9000-10800 log_steps=0 {} bin_action_starts=30 | per-agent 
t=10800-12600 log_steps=0 {} bin_action_starts=37 | per-agent 
t=12600-14400 log_steps=0 {} bin_action_starts=30 | per-agent 
t=14400-16200 log_steps=0 {} bin_action_starts=37 | per-agent 
t=16200-18000 log_steps=0 {} bin_action_starts=24 | per-agent 
t=0-18000 no critical-lane priority flips
t=0-18000 gathers in a zone not serving the critical lane at dispatch: 0/0

## S. COMPACTION SUMMARIES
t=0 n/a (scripted controller)

## X. STEP LIST
t=0 (empty)
