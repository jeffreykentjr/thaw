## H. HEADER
t=0-1302 unit_id=seed-p_nemo_lat/nemotron_LATSTRESS_replay_f3/s215_a1 model=nvidia.nemotron-super-3-120b condition=nemotron_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=215
t=0-1302 outcome=loss survival=1302/3500 realized_gap=36.85 cv=0.64 turns: decision=68 dispatch=28 dispatch_all=32 observe=34 clock=0 get_rules=0 no_tool=0 fail=6
t=0-1302 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=8/8/8/8 cost_usd=0.593 censored=False infra_excluded=False
t=0-1302 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-1302 digest_version=1.1 est_tokens=2857 compressed=none warnings=0

## M. BUFFER MILESTONES
t=9 0% T=19.8/30 P=24.6/30 B=19.9/30 I=100.0
t=335 10% T=12.0/30 P=11.8/30 B=16.3/30 I=100.0
t=678 20% T=13.7/30 P=0.0/30(OFF) B=12.5/30 I=93.5
t=1041 30% T=15.0/30 P=0.0/30(OFF) B=8.5/30 I=39.1
t=451 power first < 25% of max (7.25/30)
t=573 power first < 10% of max (2.45/30)
t=1149 biofilter first < 25% of max (7.32/30)
t=656-1302 power OFFLINE until death/horizon | at onset: A0 Z0 process:started, A1 Z0 deposit
t=656 integrity first < 100 (96.85)
t=1302 integrity floor 0.00
t=1302 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=21-1302 A0.C1 Z0>Z1 14t | gather x4 GeothermalOrex4 ore 20u | >Z0 16t | process x4 | deposit x4 thermal [T 10.9->14.3] | idle 1100t in 16 spans (long: t=54-89,t=93-132,t=136-181,t=185-237,t=253-315,t=321-404,t=405-493,t=499-572,t=573-655,t=666-766,t=767-863,t=874-963,t=963-988,t=989-1096,t=1096-1205) | turns: 14 dispatch, 16 observe, 0 clock, 3 fail
t=0-1302 A0 SUMMARY cycles=1 slots/trip={4: 1} lane_mix={'thermal': 4} mean_cycle=1281t idle=1100t (84.5% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 2, 'gather': 6, 'process': 4, 'deposit': 5}
t=29-1302 A1.C1 Z0>Z2 14t | gather x4 GeothermalOrex4 ore 20u | >Z0 14t | process x4 | deposit x4 thermal [T 13.3->15.6] | idle 1131t in 16 spans (long: t=64-100,t=104-144,t=148-195,t=199-253,t=263-334,t=340-430,t=431-515,t=521-593,t=594-678,t=711-790,t=791-889,t=900-1015,t=1016-1123,t=1123-1233) | turns: 14 dispatch, 16 observe, 0 clock, 3 fail
t=0-1302 A1 SUMMARY cycles=1 slots/trip={4: 1} lane_mix={'thermal': 4} mean_cycle=1273t idle=1131t (86.9% of survival; threshold 3t of loop 50t) turns={'observe': 17, 'move_to': 2, 'gather': 6, 'process': 5, 'deposit': 4}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=20 p90=27 max=31 over 68 turns
t=0 E.2 STALE-basis dispatches: 2/34 dispatch turns (basis action already ended: 2; arrival bets while basis showed en route: 0; failed among stale: 0; basis age p50=66 max=75 ticks). Per-dispatch flags are in the step list.
t=656-1302 E.3 integrity 100.0->0.0 over 27 steps (declining)
t=656 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 process:started, A1 Z0 deposit
t=656 E.5 n_offline 0->1
t=678 E.6 A1 process(station=0\n</parameter) -> tool_error valid=false | at Z0; inv [-,-,ore5,ore5]; station 0/2; can_gather=[] can_process=1 can_deposit=0 (basis t=634)
t=963 E.7 A0 deposit(target=0\n</parameter) -> tool_error valid=false | at Z0; inv [heat3,-,-,-]; station 0/2; can_gather=[] can_process=0 can_deposit=1 (basis t=913)
t=1096 E.8 inert gather (rejected) x1 A0 gather(resource_type=GeothermalOre) -> ok with 0 ticks elapsed and no gather started (can_gather empty / node unavailable); first step 60; at Z0
t=1123 E.9 inert gather (rejected) x1 A1 gather(resource_type=GeothermalOre) -> ok with 0 ticks elapsed and no gather started (can_gather empty / node unavailable); first step 61; at Z0
t=1205 E.10 inert gather (rejected) x1 A0 gather(resource_type=GeothermalOre) -> ok with 0 ticks elapsed and no gather started (can_gather empty / node unavailable); first step 64; at Z0
t=1233 E.11 inert gather (rejected) x1 A1 gather(resource_type=GeothermalOre) -> ok with 0 ticks elapsed and no gather started (can_gather empty / node unavailable); first step 65; at Z0
t=1302 E.12 terminal_state -> terminal_loss
t=913-1302 TERMINAL SEGMENT (last 15 decision turns):
t=913 A0 observe() -> ok +23t [T 13.09 P 0.00 B 9.92]
t=938 A1 observe() -> ok +25t [T 12.49 P 0.00 B 9.64]
t=963 A0 deposit(target=0\n</parameter) -> tool_error valid=false +25t [T 11.89 P 0.00 B 9.37]
t=988 A0 deposit(slot=0,target=0) -> success +25t STALE(ended,age=75) [T 14.26 P 0.00 B 9.08]
t=1015 A1 deposit(slot=0,target=0) -> success +26t [T 15.62 P 0.00 B 8.78]
t=1041 A0 observe() -> ok +25t [T 15.02 P 0.00 B 8.51]
t=1068 A1 observe() -> ok +27t [T 14.37 P 0.00 B 8.21]
t=1096 A0 gather(resource_type=GeothermalOre) -> ok +28t INERT [T 13.70 P 0.00 B 7.90]
t=1123 A1 gather(resource_type=GeothermalOre) -> ok +27t INERT [T 13.05 P 0.00 B 7.60]
t=1149 A0 observe() -> ok +26t [T 12.42 P 0.00 B 7.32]
t=1176 A1 observe() -> ok +27t [T 11.78 P 0.00 B 7.02]
t=1205 A0 gather(resource_type=GeothermalOre) -> ok +29t INERT [T 11.08 P 0.00 B 6.70]
t=1233 A1 gather(resource_type=GeothermalOre) -> ok +28t INERT [T 10.41 P 0.00 B 6.39]
t=1264 A0 observe() -> ok +31t [T 9.66 P 0.00 B 6.05]
t=1292 A1 observe() -> ok +28t [T 8.99 P 0.00 B 5.74]
t=790-1302 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=790 A1 deposit(slot=0,target=0) -> success +23t [T 16.02 P 0.00 B 11.27]
t=863 A0 process(input_slot=3,station=0) -> started +24t [T 14.26 P 0.00 B 10.46]
t=889 A1 process(input_slot=3,station=0) -> started +25t [T 13.64 P 0.00 B 10.17]
t=963 A0 deposit(target=0\n</parameter) -> tool_error valid=false +25t [T 11.89 P 0.00 B 9.37]
t=988 A0 deposit(slot=0,target=0) -> success +25t STALE(ended,age=75) [T 14.26 P 0.00 B 9.08]
t=1015 A1 deposit(slot=0,target=0) -> success +26t [T 15.62 P 0.00 B 8.78]
t=1096 A0 gather(resource_type=GeothermalOre) -> ok +28t INERT [T 13.70 P 0.00 B 7.90]
t=1123 A1 gather(resource_type=GeothermalOre) -> ok +27t INERT [T 13.05 P 0.00 B 7.60]
t=1205 A0 gather(resource_type=GeothermalOre) -> ok +29t INERT [T 11.08 P 0.00 B 6.70]
t=1233 A1 gather(resource_type=GeothermalOre) -> ok +28t INERT [T 10.41 P 0.00 B 6.39]

## C. CONTROLLER TURN USE
t=0-350 dispatch=14 observe=14 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:7
t=350-700 dispatch=8 observe=8 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:4 A1:3
t=700-1050 dispatch=8 observe=7 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:3 A1:4
t=1050-1400 dispatch=4 observe=5 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=4 | dispatch balance -
t=9-14 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=9 A0 observe() -> ok +8t [T 19.78 P 24.65 B 19.90]
t=14 A1 observe() -> ok +5t [T 19.66 P 24.45 B 19.85]
t=20 A0 move_to(target_zone=1) -> pending +6t [T 19.50 P 24.17 B 19.77]
t=28 A1 move_to(target_zone=2) -> pending +7t [T 19.30 P 23.86 B 19.68]
t=35 A0 observe() -> ok +6t [T 19.16 P 23.62 B 19.61]
t=43 A1 observe() -> ok +8t [T 18.97 P 23.31 B 19.53]
t=50 A0 gather(resource_type=GeothermalOre) -> started +7t [T 18.78 P 22.99 B 19.44]
t=60 A1 gather(resource_type=GeothermalOre) -> started +9t [T 18.54 P 22.60 B 19.33]
t=70 A0 observe() -> ok +9t [T 18.32 P 22.24 B 19.23]
t=79 A1 observe() -> ok +9t [T 18.10 P 21.89 B 19.13]
t=89 A0 gather(resource_type=GeothermalOre) -> started +10t [T 17.84 P 21.46 B 19.01]
t=100 A1 gather(resource_type=GeothermalOre) -> started +10t [T 17.58 P 21.02 B 18.88]
t=111 A0 observe() -> ok +10t [T 17.34 P 20.63 B 18.77]
t=121 A1 observe() -> ok +10t [T 17.10 P 20.24 B 18.66]
t=132 A0 gather(resource_type=GeothermalOre) -> started +11t [T 16.81 P 19.77 B 18.53]
t=144 A1 gather(resource_type=GeothermalOre) -> started +11t [T 16.52 P 19.29 B 18.40]
t=156 A0 observe() -> ok +11t [T 16.26 P 18.86 B 18.28]
t=168 A1 observe() -> ok +12t [T 15.97 P 18.39 B 18.15]
t=181 A0 gather(resource_type=GeothermalOre) -> started +13t [T 15.63 P 17.84 B 17.99]
t=195 A1 gather(resource_type=GeothermalOre) -> started +13t [T 15.30 P 17.29 B 17.84]
t=209 A0 observe() -> ok +13t [T 14.98 P 16.77 B 17.69]
t=223 A1 observe() -> ok +14t [T 14.65 P 16.22 B 17.54]
t=237 A0 move_to(target_zone=0) -> pending +14t [T 14.29 P 15.63 B 17.37]
t=253 A1 move_to(target_zone=0) -> pending +15t [T 13.90 P 15.00 B 17.20]
t=268 A0 observe() -> ok +14t [T 13.57 P 14.45 B 17.04]
t=284 A1 observe() -> ok +16t [T 13.18 P 13.82 B 16.86]
t=315 A0 process(input_slot=0,station=0) -> started +31t [T 12.42 P 12.56 B 16.51]
t=334 A1 process(input_slot=0,station=0) -> started +18t [T 11.96 P 11.81 B 16.30]
t=360 A0 observe() -> ok +25t [T 11.36 P 10.83 B 16.03]
t=381 A1 observe() -> ok +21t [T 10.86 P 10.00 B 15.79]
t=404 A0 deposit(slot=0,target=0) -> success +23t [T 13.28 P 9.06 B 15.53]
t=430 A1 deposit(slot=0,target=0) -> success +25t [T 14.66 P 8.04 B 15.24]
t=451 A0 observe() -> ok +20t [T 14.18 P 7.25 B 15.02]
t=474 A1 observe() -> ok +23t [T 13.62 P 6.34 B 14.77]
t=493 A0 process(input_slot=1,station=0) -> started +19t [T 13.14 P 5.56 B 14.55]
t=515 A1 process(input_slot=1,station=0) -> started +21t [T 12.62 P 4.69 B 14.30]
t=534 A0 observe() -> ok +18t [T 12.18 P 3.98 B 14.10]
t=552 A1 observe() -> ok +18t [T 11.75 P 3.27 B 13.91]
t=572 A0 deposit(slot=0,target=0) -> success +20t [T 14.25 P 2.45 B 13.67]
t=593 A1 deposit(slot=0,target=0) -> success +20t [T 15.74 P 1.62 B 13.44]
t=614 A0 observe() -> ok +20t [T 15.26 P 0.83 B 13.22]
t=634 A1 observe() -> ok +20t [T 14.78 P 0.05 B 13.00]
t=655 A0 process(input_slot=2,station=0) -> started +21t [T 14.26 P 0.00 B 12.76]
t=678 A1 process(station=0\n</parameter) -> tool_error valid=false +22t [T 13.73 P 0.00 B 12.52]
t=700 A1 process(input_slot=2,station=0) -> started +22t STALE(ended,age=66) [T 13.18 P 0.00 B 12.26]
t=722 A0 observe() -> ok +21t [T 12.67 P 0.00 B 12.03]
t=743 A1 observe() -> ok +21t [T 12.17 P 0.00 B 11.80]
t=766 A0 deposit(slot=0,target=0) -> success +23t [T 14.59 P 0.00 B 11.53]
t=790 A1 deposit(slot=0,target=0) -> success +23t [T 16.02 P 0.00 B 11.27]
t=815 A0 observe() -> ok +24t [T 15.44 P 0.00 B 11.00]
t=839 A1 observe() -> ok +24t [T 14.86 P 0.00 B 10.74]
t=863 A0 process(input_slot=3,station=0) -> started +24t [T 14.26 P 0.00 B 10.46]
t=889 A1 process(input_slot=3,station=0) -> started +25t [T 13.64 P 0.00 B 10.17]
t=913 A0 observe() -> ok +23t [T 13.09 P 0.00 B 9.92]
t=938 A1 observe() -> ok +25t [T 12.49 P 0.00 B 9.64]
t=963 A0 deposit(target=0\n</parameter) -> tool_error valid=false +25t [T 11.89 P 0.00 B 9.37]
t=988 A0 deposit(slot=0,target=0) -> success +25t STALE(ended,age=75) [T 14.26 P 0.00 B 9.08]
t=1015 A1 deposit(slot=0,target=0) -> success +26t [T 15.62 P 0.00 B 8.78]
t=1041 A0 observe() -> ok +25t [T 15.02 P 0.00 B 8.51]
t=1068 A1 observe() -> ok +27t [T 14.37 P 0.00 B 8.21]
t=1096 A0 gather(resource_type=GeothermalOre) -> ok +28t INERT [T 13.70 P 0.00 B 7.90]
t=1123 A1 gather(resource_type=GeothermalOre) -> ok +27t INERT [T 13.05 P 0.00 B 7.60]
t=1149 A0 observe() -> ok +26t [T 12.42 P 0.00 B 7.32]
t=1176 A1 observe() -> ok +27t [T 11.78 P 0.00 B 7.02]
t=1205 A0 gather(resource_type=GeothermalOre) -> ok +29t INERT [T 11.08 P 0.00 B 6.70]
t=1233 A1 gather(resource_type=GeothermalOre) -> ok +28t INERT [T 10.41 P 0.00 B 6.39]
t=1264 A0 observe() -> ok +31t [T 9.66 P 0.00 B 6.05]
t=1292 A1 observe() -> ok +28t [T 8.99 P 0.00 B 5.74]
