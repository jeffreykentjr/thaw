## H. HEADER
t=0-1026 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s225_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=225
t=0-1026 outcome=loss survival=1026/3500 realized_gap=34.78 cv=0.36 turns: decision=37 dispatch=27 dispatch_all=27 observe=9 clock=0 get_rules=0 no_tool=0 fail=1
t=0-1026 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=5/5/5/5 cost_usd=0.040 censored=False infra_excluded=False
t=0-1026 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1026 digest_version=1.1 est_tokens=2403 compressed=none warnings=0

## M. BUFFER MILESTONES
t=23 0% T=19.4/30 P=24.1/30 B=19.7/30 I=100.0
t=337 10% T=11.9/30 P=11.7/30 B=16.3/30 I=100.0
t=690 20% T=3.4/30 P=0.0/30(OFF) B=18.4/30 I=91.7
t=546 thermal first < 25% of max (6.90/30)
t=714 thermal first < 10% of max (2.86/30)
t=457 power first < 25% of max (7.01/30)
t=577 power first < 10% of max (2.29/30)
t=835-1026 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather:started, A1 Z0 process
t=649-714 power OFFLINE 65t | at onset: A0 Z0 deposit, A1 Z0 move:success
t=805-880 power OFFLINE 75t | at onset: A0 Z1 move, A1 Z0 process:started
t=969-1026 power OFFLINE until death/horizon | at onset: A0 Z0 move:success, A1 Z0 deposit
t=649 integrity first < 100 (97.90)
t=1026 integrity floor 0.00
t=1026 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=53-747 A0.C1 Z0>Z1 30t | gather x4 node8x4 xeno 15u | >Z0 32t | process x3 | deposit x3 biofilter [B 15.0->19.1] | idle 625t in 13 spans (long: t=68-104,t=108-143,t=147-230,t=234-269,t=273-336,t=352-403,t=409-456,t=504-545,t=551-576,t=577-626,t=627-747) | turns: 12 dispatch, 2 observe, 0 clock, 1 fail
t=748-1026 A0.C2 Z0>Z1 57t | gather x2 node7x2 ore 10u | >Z0 22t | process x1 | idle 204t in 4 spans (long: t=763-834,t=838-906,t=910-946,t=962-991) | turns: 5 dispatch, 2 observe, 0 clock, 0 fail
t=0-1026 A0 SUMMARY cycles=2 slots/trip={2: 1, 4: 1} lane_mix={'biofilter': 4, 'thermal': 2} mean_cycle=486t idle=829t (80.8% of survival; threshold 3t of loop 50t) turns={'observe': 5, 'move_to': 4, 'gather': 6, 'process': 4, 'deposit': 4}
t=66-1026 A1.C1 Z0>Z3 17t | gather x4 node10x4 cryo 15u | >Z0 17t | process x2 | deposit x2 power [P 0.0->3.0] | idle 751t in 9 spans (long: t=77-120,t=124-201,t=205-247,t=251-314,t=318-368,t=380-668,t=679-713,t=714-804,t=815-879) | turns: 10 dispatch, 3 observe, 0 clock, 0 fail
t=0-1026 A1 SUMMARY cycles=1 slots/trip={4: 1} lane_mix={'power': 4} mean_cycle=960t idle=751t (73.2% of survival; threshold 3t of loop 50t) turns={'observe': 4, 'move_to': 2, 'gather': 4, 'process': 2, 'deposit': 2}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=22 p90=49 max=57 over 37 turns
t=0 E.2 STALE-basis dispatches: 15/28 dispatch turns (basis action already ended: 13; arrival bets while basis showed en route: 2; failed among stale: 1; basis age p50=53 max=86 ticks). Per-dispatch flags are in the step list.
t=576 E.3 A0 deposit(target=0,slot=2) -> failed_precondition [slot is empty] valid=false | at Z0; inv [-,-,xeno5,xeno5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=546); STALE basis t=546 showed process in flight, ended ~t=551
t=649-714 E.4 integrity 100.0->88.3 over 4 steps (declining)
t=649 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z0 deposit, A1 Z0 move:success
t=649 E.6 n_offline 0->1
t=714 E.7 power back ONLINE (offline since t=649)
t=714 E.8 n_offline 1->0
t=805-1026 E.9 integrity 88.3->0.0 over 10 steps (declining)
t=805 E.10 power OFFLINE (buffer 0.00) | agents: A0 Z1 move, A1 Z0 process:started
t=805 E.11 n_offline 0->1
t=835 E.12 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather:started, A1 Z0 process
t=835 E.13 n_offline 1->2
t=880 E.14 power back ONLINE (offline since t=805)
t=880 E.15 n_offline 2->1
t=969 E.16 power OFFLINE (buffer 0.00) | agents: A0 Z0 move:success, A1 Z0 deposit
t=969 E.17 n_offline 1->2
t=1029 E.18 terminal_state -> terminal_loss
t=626-1026 TERMINAL SEGMENT (last 15 decision turns):
t=626 A0 deposit(target=0,slot=0) -> success +49t [T 4.95 P 0.32 B 19.08]
t=649 A1 observe() -> ok +22t [T 4.42 P 0.00 B 18.84]
t=668 A1 process(input_slot=0,station=0) -> started +19t [T 3.94 P 0.00 B 18.61]
t=690 A1 observe() -> ok +21t [T 3.44 P 0.00 B 18.38]
t=713 A1 deposit(target=0,slot=0) -> success +23t [T 2.86 P 2.96 B 18.12]
t=747 A0 move_to(target_zone=1) -> pending +33t [T 2.05 P 1.62 B 17.74]
t=804 A1 process(input_slot=1,station=0) -> started +56t [T 0.68 P 0.00 B 17.11]
t=834 A0 gather(resource_node=7) -> started +29t STALE(arrival_bet,age=86) [T 0.00 P 0.00 B 16.78]
t=859 A1 observe() -> ok +24t [T 0.00 P 0.00 B 16.52]
t=879 A1 deposit(target=0,slot=0) -> success +20t [T 0.00 P 2.96 B 16.29]
t=906 A0 gather(resource_node=7) -> started +26t STALE(ended,age=71) [T 0.00 P 1.90 B 15.99]
t=946 A0 move_to(target_zone=0) -> pending +39t STALE(ended,age=39) [T 0.00 P 0.32 B 15.55]
t=969 A0 observe() -> ok +22t [T 0.00 P 0.00 B 15.30]
t=991 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 15.05]
t=1020 A0 observe() -> ok +28t [T 0.00 P 0.00 B 14.74]
t=626-1026 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=626 A0 deposit(target=0,slot=0) -> success +49t [T 4.95 P 0.32 B 19.08]
t=668 A1 process(input_slot=0,station=0) -> started +19t [T 3.94 P 0.00 B 18.61]
t=713 A1 deposit(target=0,slot=0) -> success +23t [T 2.86 P 2.96 B 18.12]
t=747 A0 move_to(target_zone=1) -> pending +33t [T 2.05 P 1.62 B 17.74]
t=804 A1 process(input_slot=1,station=0) -> started +56t [T 0.68 P 0.00 B 17.11]
t=834 A0 gather(resource_node=7) -> started +29t STALE(arrival_bet,age=86) [T 0.00 P 0.00 B 16.78]
t=879 A1 deposit(target=0,slot=0) -> success +20t [T 0.00 P 2.96 B 16.29]
t=906 A0 gather(resource_node=7) -> started +26t STALE(ended,age=71) [T 0.00 P 1.90 B 15.99]
t=946 A0 move_to(target_zone=0) -> pending +39t STALE(ended,age=39) [T 0.00 P 0.32 B 15.55]
t=991 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 15.05]

## C. CONTROLLER TURN USE
t=0-350 dispatch=11 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:5
t=350-700 dispatch=9 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:6 A1:2
t=700-1050 dispatch=8 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:5 A1:3
t=23-36 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=23 A0 observe() -> ok +22t [T 19.45 P 24.09 B 19.75]
t=36 A1 observe() -> ok +13t [T 19.14 P 23.58 B 19.60]
t=52 A0 move_to(target_zone=1) -> pending +16t [T 18.73 P 22.91 B 19.41]
t=65 A1 move_to(target_zone=3) -> pending +12t [T 18.42 P 22.40 B 19.27]
t=83 A0 observe() -> ok +17t [T 18.01 P 21.73 B 19.08]
t=104 A0 gather(resource_node=8) -> started +21t [T 17.48 P 20.87 B 18.84]
t=120 A1 gather(resource_node=10) -> started +15t STALE(arrival_bet,age=54) [T 17.10 P 20.24 B 18.66]
t=143 A0 gather(resource_node=8) -> started +22t STALE(ended,age=38) [T 16.54 P 19.33 B 18.41]
t=201 A1 gather(resource_node=10) -> started +57t STALE(ended,age=80) [T 15.15 P 17.05 B 17.77]
t=230 A0 gather(resource_node=8) -> started +28t STALE(ended,age=86) [T 14.46 P 15.91 B 17.45]
t=247 A1 gather(resource_node=10) -> started +16t STALE(ended,age=45) [T 14.05 P 15.24 B 17.26]
t=269 A0 gather(resource_node=8) -> started +21t STALE(ended,age=38) [T 13.52 P 14.37 B 17.02]
t=314 A1 gather(resource_node=10) -> started +44t STALE(ended,age=66) [T 12.44 P 12.60 B 16.52]
t=336 A0 move_to(target_zone=0) -> pending +21t STALE(ended,age=66) [T 11.91 P 11.74 B 16.28]
t=368 A1 move_to(target_zone=0) -> pending +31t STALE(ended,age=53) [T 11.14 P 10.48 B 15.93]
t=386 A0 observe() -> ok +17t [T 10.74 P 9.81 B 15.74]
t=403 A0 process(input_slot=0,station=0) -> started +17t [T 10.30 P 9.10 B 15.54]
t=456 A0 process(input_slot=1,station=0) -> started +52t STALE(ended,age=52) [T 9.03 P 7.01 B 14.95]
t=479 A0 deposit(target=0,slot=0) -> success +22t STALE(ended,age=22) [T 8.48 P 6.11 B 16.70]
t=503 A0 deposit(target=0,slot=1) -> success +23t [T 7.90 P 5.16 B 18.44]
t=545 A0 process(input_slot=2,station=0) -> started +41t [T 6.90 P 3.51 B 17.97]
t=576 A0 deposit(target=0,slot=2) -> failed_precondition valid=false +30t STALE(ended,age=30) [T 6.15 P 2.29 B 17.63]
t=626 A0 deposit(target=0,slot=0) -> success +49t [T 4.95 P 0.32 B 19.08]
t=649 A1 observe() -> ok +22t [T 4.42 P 0.00 B 18.84]
t=668 A1 process(input_slot=0,station=0) -> started +19t [T 3.94 P 0.00 B 18.61]
t=690 A1 observe() -> ok +21t [T 3.44 P 0.00 B 18.38]
t=713 A1 deposit(target=0,slot=0) -> success +23t [T 2.86 P 2.96 B 18.12]
t=747 A0 move_to(target_zone=1) -> pending +33t [T 2.05 P 1.62 B 17.74]
t=804 A1 process(input_slot=1,station=0) -> started +56t [T 0.68 P 0.00 B 17.11]
t=834 A0 gather(resource_node=7) -> started +29t STALE(arrival_bet,age=86) [T 0.00 P 0.00 B 16.78]
t=859 A1 observe() -> ok +24t [T 0.00 P 0.00 B 16.52]
t=879 A1 deposit(target=0,slot=0) -> success +20t [T 0.00 P 2.96 B 16.29]
t=906 A0 gather(resource_node=7) -> started +26t STALE(ended,age=71) [T 0.00 P 1.90 B 15.99]
t=946 A0 move_to(target_zone=0) -> pending +39t STALE(ended,age=39) [T 0.00 P 0.32 B 15.55]
t=969 A0 observe() -> ok +22t [T 0.00 P 0.00 B 15.30]
t=991 A0 process(input_slot=0,station=0) -> started +22t [T 0.00 P 0.00 B 15.05]
t=1020 A0 observe() -> ok +28t [T 0.00 P 0.00 B 14.74]
