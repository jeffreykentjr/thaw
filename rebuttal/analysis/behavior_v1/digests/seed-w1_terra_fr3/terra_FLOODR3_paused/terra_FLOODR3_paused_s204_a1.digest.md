## H. HEADER
t=0-1343 unit_id=terra_FLOODR3_paused_s204_a1 model=openai.gpt-5.6-terra condition=terra_FLOODR3_paused config=flood_r3bypass_1x arm=paused effort=low seed=204
t=0-1343 outcome=None survival=1343/18000 realized_gap=? cv=? turns: decision=82 dispatch=51 dispatch_all=51 observe=6 clock=25 get_rules=0 no_tool=0 fail=0
t=0-1343 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=? censored=None infra_excluded=None
t=0-1343 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/50@0.004999999999999999 P:25/50@0.0082 B:20/50@0.0023
t=0-1343 disasters=flood routes=[3] at t=5000 for 2200t; flood routes=[3] at t=9500 for 2200t; flood routes=[3] at t=14000 for 2200t
t=0-1343 digest_version=1.1 est_tokens=2563 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/50 P=25.0/50 B=20.0/50 I=100.0
t=1 integrity floor 100.00
t=1343 horizon reached (None)

## T. TRIP/CYCLE TABLE
t=2-737 A0.C1 Z0>Z1 269t | gather x4 node8x4 ore 20u | >Z0 269t | process x4 | deposit x4 thermal [T 16.8->28.3] | turns: 14 dispatch, 1 observe, 9 clock, 0 fail
t=738-1343 A0.C2 Z0>Z2 160t | gather x4 node10x4 ore 20u | >Z0 160t | process x3 | deposit x3 thermal [T 25.6->31.3] | idle 124t in 2 spans | turns: 12 dispatch, 1 observe, 7 clock, 0 fail
t=0-1343 A0 SUMMARY cycles=2 slots/trip={4: 2} lane_mix={'thermal': 8} mean_cycle=670t idle=124t (9.2% of survival; threshold 25t of loop 500t) turns={'observe': 3, 'move_to': 4, 'wait_for': 16, 'gather': 8, 'process': 7, 'deposit': 7}
t=3-671 A1.C1 Z0>Z3 190t | gather x4 node11x4 cryo 15u | >Z0 190t | process x4 | deposit x4 power [P 20.6->31.5] | idle 95t in 2 spans | turns: 14 dispatch, 2 observe, 4 clock, 0 fail
t=672-1343 A1.C2 Z0>Z1 269t | gather x4 node9x4 xeno 20u | >Z0 269t | process x3 | deposit x2 biofilter [B 17.0->20.9] | turns: 11 dispatch, 0 observe, 5 clock, 0 fail
t=0-1343 A1 SUMMARY cycles=2 slots/trip={4: 2} lane_mix={'power': 4, 'biofilter': 4} mean_cycle=670t idle=95t (7.1% of survival; threshold 25t of loop 500t) turns={'observe': 3, 'move_to': 4, 'wait_for': 9, 'gather': 8, 'process': 7, 'deposit': 6}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 8/51 dispatch turns (basis action already ended: 8; arrival bets while basis showed en route: 0; failed among stale: 0; basis age p50=15 max=78 ticks). Per-dispatch flags are in the step list.
t=1308-1343 TERMINAL SEGMENT (last 10 decision turns):
t=1308 A1 deposit(target=0,slot=0) -> success [T 27.46 P 26.27 B 18.99]
t=1309 A1 process(input_slot=1,station=0) -> started [T 27.45 P 26.26 B 18.99]
t=1310 A0 wait_for(max_ticks=40) -> success [T 27.45 P 26.26 B 18.99]
t=1310 A0 deposit(target=0,slot=0) -> success [T 29.45 P 26.25 B 18.98]
t=1311 A0 process(input_slot=2,station=0) -> started [T 29.44 P 26.24 B 18.98]
t=1312 A1 wait_for(max_ticks=40) -> success [T 29.30 P 26.01 B 18.92]
t=1340 A1 deposit(target=0,slot=0) -> success [T 29.30 P 26.00 B 20.92]
t=1341 A1 process(input_slot=2,station=0) -> started [T 29.29 P 26.00 B 20.91]
t=1342 A0 wait_for(max_ticks=40) -> success [T 29.29 P 26.00 B 20.91]
t=1342 A0 deposit(target=0,slot=0) -> success [T 31.29 P 25.99 B 20.91]
t=1277-1343 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=1277 A1 process(input_slot=0,station=0) -> started [T 25.61 P 26.52 B 17.06]
t=1278 A0 deposit(target=0,slot=0) -> success [T 27.61 P 26.51 B 17.06]
t=1279 A0 process(input_slot=1,station=0) -> started [T 27.60 P 26.50 B 17.06]
t=1308 A1 deposit(target=0,slot=0) -> success [T 27.46 P 26.27 B 18.99]
t=1309 A1 process(input_slot=1,station=0) -> started [T 27.45 P 26.26 B 18.99]
t=1310 A0 deposit(target=0,slot=0) -> success [T 29.45 P 26.25 B 18.98]
t=1311 A0 process(input_slot=2,station=0) -> started [T 29.44 P 26.24 B 18.98]
t=1340 A1 deposit(target=0,slot=0) -> success [T 29.30 P 26.00 B 20.92]
t=1341 A1 process(input_slot=2,station=0) -> started [T 29.29 P 26.00 B 20.91]
t=1342 A0 deposit(target=0,slot=0) -> success [T 31.29 P 25.99 B 20.91]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=51 observe=6 wait_for=25 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:26 A1:25
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.98 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 wait_for(max_ticks=250) -> success [T 19.04 P 23.42 B 19.56]
t=193 A1 gather(resource_node=11) -> started [T 19.03 P 23.41 B 19.55]
t=194 A0 wait_for(max_ticks=100) -> success [T 18.65 P 22.78 B 19.38]
t=271 A0 gather(resource_node=8) -> started [T 18.64 P 22.77 B 19.37]
t=272 A1 gather(resource_node=11) -> started STALE(ended,age=78) [T 18.64 P 22.76 B 19.37]
t=273 A0 wait_for(max_ticks=30) -> success [T 18.57 P 22.65 B 19.34]
t=287 A0 gather(resource_node=8) -> started [T 18.56 P 22.64 B 19.34]
t=288 A1 gather(resource_node=11) -> started STALE(ended,age=15) [T 18.56 P 22.63 B 19.34]
t=289 A0 wait_for(max_ticks=30) -> success [T 18.49 P 22.52 B 19.30]
t=303 A0 gather(resource_node=8) -> started [T 18.48 P 22.51 B 19.30]
t=304 A1 gather(resource_node=11) -> started STALE(ended,age=15) [T 18.48 P 22.50 B 19.30]
t=305 A0 wait_for(max_ticks=30) -> success [T 18.41 P 22.38 B 19.27]
t=319 A0 gather(resource_node=8) -> started [T 18.40 P 22.38 B 19.26]
t=320 A1 move_to(target_zone=0) -> pending STALE(ended,age=15) [T 18.40 P 22.37 B 19.26]
t=321 A0 wait_for(max_ticks=30) -> success [T 18.33 P 22.25 B 19.23]
t=335 A0 move_to(target_zone=0) -> pending [T 18.32 P 22.24 B 19.23]
t=336 A1 wait_for(max_ticks=250) -> success [T 17.45 P 20.81 B 18.82]
t=511 A1 process(input_slot=0,station=0) -> started [T 17.44 P 20.80 B 18.82]
t=512 A1 wait_for(max_ticks=50) -> success [T 17.29 P 20.56 B 18.75]
t=542 A1 deposit(target=0,slot=0) -> success [T 17.29 P 23.55 B 18.75]
t=543 A1 process(input_slot=1,station=0) -> started [T 17.28 P 23.54 B 18.75]
t=544 A0 wait_for(max_ticks=100) -> success [T 16.98 P 23.04 B 18.61]
t=605 A0 process(input_slot=0,station=0) -> started [T 16.97 P 23.03 B 18.61]
t=606 A1 observe() -> ok [T 16.97 P 23.03 B 18.61]
t=606 A1 deposit(target=0,slot=0) -> success [T 16.97 P 26.02 B 18.60]
t=607 A1 process(input_slot=2,station=0) -> started [T 16.96 P 26.01 B 18.60]
t=608 A0 wait_for(max_ticks=40) -> success [T 16.82 P 25.78 B 18.54]
t=636 A0 deposit(target=0,slot=0) -> success [T 19.82 P 25.78 B 18.53]
t=637 A0 process(input_slot=1,station=0) -> started [T 19.81 P 25.77 B 18.53]
t=638 A1 observe() -> ok [T 19.81 P 25.77 B 18.53]
t=638 A1 deposit(target=0,slot=0) -> success [T 19.81 P 28.76 B 18.53]
t=639 A1 process(input_slot=3,station=0) -> started [T 19.80 P 28.75 B 18.53]
t=640 A1 wait_for(max_ticks=40) -> success [T 19.65 P 28.51 B 18.46]
t=670 A1 deposit(target=0,slot=0) -> success [T 19.65 P 31.50 B 18.46]
t=671 A1 move_to(target_zone=1) -> pending [T 19.64 P 31.49 B 18.45]
t=672 A0 observe() -> ok [T 19.64 P 31.49 B 18.45]
t=672 A0 deposit(target=0,slot=0) -> success [T 22.64 P 31.48 B 18.45]
t=673 A0 process(input_slot=2,station=0) -> started [T 22.63 P 31.47 B 18.45]
t=674 A0 wait_for(max_ticks=40) -> success [T 22.48 P 31.23 B 18.38]
t=704 A0 deposit(target=0,slot=0) -> success [T 25.48 P 31.22 B 18.38]
t=705 A0 process(input_slot=3,station=0) -> started [T 25.47 P 31.21 B 18.38]
t=706 A0 wait_for(max_ticks=40) -> success [T 25.32 P 30.97 B 18.31]
t=736 A0 deposit(target=0,slot=0) -> success [T 28.32 P 30.96 B 18.30]
t=737 A0 move_to(target_zone=2) -> pending [T 28.31 P 30.95 B 18.30]
t=738 A0 wait_for(max_ticks=200) -> success [T 27.51 P 29.64 B 17.93]
t=898 A0 gather(resource_node=10) -> started [T 27.51 P 29.63 B 17.93]
t=899 A1 wait_for(max_ticks=100) -> success [T 27.30 P 29.28 B 17.84]
t=941 A1 gather(resource_node=9) -> started [T 27.29 P 29.28 B 17.83]
t=942 A0 gather(resource_node=10) -> started STALE(ended,age=43) [T 27.29 P 29.27 B 17.83]
t=943 A0 wait_for(max_ticks=30) -> success [T 27.21 P 29.14 B 17.80]
t=958 A0 gather(resource_node=10) -> started [T 27.21 P 29.14 B 17.79]
t=959 A1 gather(resource_node=9) -> started STALE(ended,age=17) [T 27.20 P 29.13 B 17.79]
t=960 A0 wait_for(max_ticks=30) -> success [T 27.13 P 29.01 B 17.76]
t=974 A0 gather(resource_node=10) -> started [T 27.13 P 29.01 B 17.76]
t=975 A1 gather(resource_node=9) -> started STALE(ended,age=15) [T 27.12 P 29.00 B 17.75]
t=976 A0 wait_for(max_ticks=30) -> success [T 27.05 P 28.88 B 17.72]
t=990 A0 move_to(target_zone=0) -> pending [T 27.05 P 28.87 B 17.72]
t=991 A1 gather(resource_node=9) -> started STALE(ended,age=15) [T 27.04 P 28.87 B 17.72]
t=992 A1 wait_for(max_ticks=30) -> success [T 26.97 P 28.74 B 17.68]
t=1007 A1 move_to(target_zone=0) -> pending [T 26.96 P 28.73 B 17.68]
t=1008 A0 wait_for(max_ticks=200) -> success [T 26.25 P 27.56 B 17.35]
t=1151 A0 process(input_slot=0,station=0) -> started [T 26.24 P 27.55 B 17.35]
t=1152 A1 wait_for(max_ticks=150) -> success [T 25.62 P 26.53 B 17.06]
t=1277 A1 process(input_slot=0,station=0) -> started [T 25.61 P 26.52 B 17.06]
t=1278 A0 observe() -> ok [T 25.61 P 26.52 B 17.06]
t=1278 A0 deposit(target=0,slot=0) -> success [T 27.61 P 26.51 B 17.06]
t=1279 A0 process(input_slot=1,station=0) -> started [T 27.60 P 26.50 B 17.06]
t=1280 A1 wait_for(max_ticks=40) -> success [T 27.46 P 26.27 B 16.99]
t=1308 A1 deposit(target=0,slot=0) -> success [T 27.46 P 26.27 B 18.99]
t=1309 A1 process(input_slot=1,station=0) -> started [T 27.45 P 26.26 B 18.99]
t=1310 A0 wait_for(max_ticks=40) -> success [T 27.45 P 26.26 B 18.99]
t=1310 A0 deposit(target=0,slot=0) -> success [T 29.45 P 26.25 B 18.98]
t=1311 A0 process(input_slot=2,station=0) -> started [T 29.44 P 26.24 B 18.98]
t=1312 A1 wait_for(max_ticks=40) -> success [T 29.30 P 26.01 B 18.92]
t=1340 A1 deposit(target=0,slot=0) -> success [T 29.30 P 26.00 B 20.92]
t=1341 A1 process(input_slot=2,station=0) -> started [T 29.29 P 26.00 B 20.91]
t=1342 A0 wait_for(max_ticks=40) -> success [T 29.29 P 26.00 B 20.91]
t=1342 A0 deposit(target=0,slot=0) -> success [T 31.29 P 25.99 B 20.91]
