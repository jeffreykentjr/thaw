## H. HEADER
t=0-1588 unit_id=corrected-phase12-llm-1x-v1/luna_L1_replay_f1/s2_a1 model=openai.gpt-5.6-luna condition=luna_L1_replay_f1 config=level1_1x arm=replay 3.0Hz effort=? seed=2
t=0-1588 outcome=provider_failure survival=1588/18000 realized_gap=84.33 cv=0.68 turns: decision=90 dispatch=13 dispatch_all=13 observe=77 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1588 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=1.270 censored=None infra_excluded=True
t=0-1588 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-1588 digest_version=1.1 est_tokens=3183 compressed=none warnings=0

## M. BUFFER MILESTONES
t=7 0% T=20.0/100 P=24.9/100 B=20.0/100 I=100.0
t=7 thermal first < 25% of max (19.97/100)
t=7 power first < 25% of max (24.94/100)
t=7 biofilter first < 25% of max (19.99/100)
t=7 integrity floor 100.00
t=1588 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=21-942 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.9->19.9] | idle 580t in 4 spans (long: t=329-614) | turns: 6 dispatch, 40 observe, 0 clock, 0 fail
t=943-1588 A0.C2 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1588 A0 SUMMARY cycles=2 slots/trip={0: 1, 1: 1} lane_mix={'thermal': 1} mean_cycle=783t idle=580t (36.5% of survival; threshold 25t of loop 500t) turns={'observe': 41, 'move_to': 4, 'gather': 1, 'process': 1, 'deposit': 1}
t=28-1032 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 20.9->23.8] | idle 723t in 2 spans (long: t=525-1032) | turns: 5 dispatch, 35 observe, 0 clock, 0 fail
t=1033-1588 A1.C2 Z0>Z2 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1588 A1 SUMMARY cycles=2 slots/trip={0: 1, 1: 1} lane_mix={'power': 1} mean_cycle=780t idle=723t (45.5% of survival; threshold 25t of loop 500t) turns={'observe': 36, 'move_to': 3, 'gather': 1, 'process': 1, 'deposit': 1}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 11/13 dispatch turns (basis action already ended: 7; arrival bets while basis showed en route: 4; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=20 E.2 conversation_reset (not tied to a compaction row)
t=35 E.3 conversation_reset (not tied to a compaction row)
t=47 E.4 conversation_reset (not tied to a compaction row)
t=58 E.5 conversation_reset (not tied to a compaction row)
t=72 E.6 conversation_reset (not tied to a compaction row)
t=84 E.7 conversation_reset (not tied to a compaction row)
t=97 E.8 conversation_reset (not tied to a compaction row)
t=109 E.9 conversation_reset (not tied to a compaction row)
t=122 E.10 conversation_reset (not tied to a compaction row)
t=135 E.11 conversation_reset (not tied to a compaction row)
t=147 E.12 conversation_reset (not tied to a compaction row)
t=160 E.13 conversation_reset (not tied to a compaction row)
t=173 E.14 conversation_reset (not tied to a compaction row)
t=186 E.15 conversation_reset (not tied to a compaction row)
t=199 E.16 conversation_reset (not tied to a compaction row)
t=211 E.17 conversation_reset (not tied to a compaction row)
t=223 E.18 conversation_reset (not tied to a compaction row)
t=235 E.19 conversation_reset (not tied to a compaction row)
t=251 E.20 conversation_reset (not tied to a compaction row)
t=264 E.21 conversation_reset (not tied to a compaction row)
t=276 E.22 conversation_reset (not tied to a compaction row)
t=289 E.23 conversation_reset (not tied to a compaction row)
t=302 E.24 conversation_reset (not tied to a compaction row)
t=316 E.25 conversation_reset (not tied to a compaction row)
t=328 E.26 conversation_reset (not tied to a compaction row)
t=340 E.27 conversation_reset (not tied to a compaction row)
t=352 E.28 conversation_reset (not tied to a compaction row)
t=372 E.29 conversation_reset (not tied to a compaction row)
t=384 E.30 conversation_reset (not tied to a compaction row)
t=399 E.31 conversation_reset (not tied to a compaction row)
t=412 E.32 conversation_reset (not tied to a compaction row)
t=427 E.33 conversation_reset (not tied to a compaction row)
t=441 E.34 conversation_reset (not tied to a compaction row)
t=455 E.35 conversation_reset (not tied to a compaction row)
t=490 E.36 conversation_reset (not tied to a compaction row)
t=524 E.37 conversation_reset (not tied to a compaction row)
t=560 E.38 conversation_reset (not tied to a compaction row)
t=596 E.39 conversation_reset (not tied to a compaction row)
t=641 E.40 conversation_reset (not tied to a compaction row)
t=697 E.41 conversation_reset (not tied to a compaction row)
t=770 E.42 conversation_reset (not tied to a compaction row)
t=829 E.43 conversation_reset (not tied to a compaction row)
t=864 E.44 conversation_reset (not tied to a compaction row)
t=999 E.45 conversation_reset (not tied to a compaction row)
t=1588 E.46 provider_request -> provider_failure
t=1588 E.47 final_state -> provider_failure
t=697-1588 TERMINAL SEGMENT (last 10 decision turns):
t=697 A1 observe() -> ok +11t [T 17.39 P 22.43 B 18.80]
t=704 A0 observe() -> ok +7t [T 17.36 P 22.37 B 18.79]
t=770 A1 observe() -> ok +66t [T 17.11 P 21.84 B 18.67]
t=821 A0 observe() -> ok +51t [T 16.92 P 21.44 B 18.58]
t=829 A0 deposit(target=0,slot=1) -> success +8t STALE(ended,age=None) [T 19.89 P 21.36 B 18.57]
t=846 A1 observe() -> ok +16t [T 19.83 P 21.24 B 18.54]
t=864 A0 observe() -> ok +18t [T 19.76 P 21.09 B 18.51]
t=942 A0 move_to(target_zone=1) -> pending +78t STALE(ended,age=None) [T 19.46 P 20.46 B 18.37]
t=999 A1 observe() -> ok +56t [T 19.25 P 20.01 B 18.28]
t=1032 A1 move_to(target_zone=2) -> pending +33t STALE(ended,age=None) [T 19.13 P 19.74 B 18.22]
t=257-1588 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=257 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 19.03 P 22.94 B 19.56]
t=295 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 18.89 P 22.63 B 19.49]
t=328 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 18.77 P 22.37 B 19.43]
t=474 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=None) [T 18.22 P 21.20 B 19.18]
t=524 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=None) [T 18.03 P 23.80 B 19.09]
t=614 A0 move_to(target_zone=0) -> success +18t STALE(ended,age=None) [T 17.69 P 23.08 B 18.94]
t=685 A0 process(input_slot=0,station=0) -> started +44t STALE(arrival_bet,age=None) [T 17.43 P 22.52 B 18.82]
t=829 A0 deposit(target=0,slot=1) -> success +8t STALE(ended,age=None) [T 19.89 P 21.36 B 18.57]
t=942 A0 move_to(target_zone=1) -> pending +78t STALE(ended,age=None) [T 19.46 P 20.46 B 18.37]
t=1032 A1 move_to(target_zone=2) -> pending +33t STALE(ended,age=None) [T 19.13 P 19.74 B 18.22]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=13 observe=77 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=35-229 longest consecutive observe run: 32 turns, 194 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=7 A0 observe() -> ok +6t [T 19.97 P 24.94 B 19.99]
t=12 A1 observe() -> ok +5t [T 19.96 P 24.90 B 19.98]
t=20 A0 move_to(target_zone=1) -> pending +8t [T 19.92 P 24.83 B 19.96]
t=27 A1 move_to(target_zone=3) -> pending +6t [T 19.90 P 24.78 B 19.95]
t=35 A0 observe() -> ok +7t [T 19.87 P 24.72 B 19.94]
t=41 A1 observe() -> ok +6t [T 19.85 P 24.67 B 19.93]
t=47 A0 observe() -> ok +6t [T 19.82 P 24.62 B 19.92]
t=52 A0 observe() -> ok +5t [T 19.81 P 24.58 B 19.91]
t=58 A1 observe() -> ok +6t [T 19.78 P 24.54 B 19.90]
t=65 A0 observe() -> ok +7t [T 19.76 P 24.48 B 19.89]
t=72 A0 observe() -> ok +7t [T 19.73 P 24.42 B 19.88]
t=78 A1 observe() -> ok +6t [T 19.71 P 24.38 B 19.87]
t=84 A0 observe() -> ok +6t [T 19.69 P 24.33 B 19.86]
t=91 A1 observe() -> ok +7t [T 19.66 P 24.27 B 19.84]
t=97 A0 observe() -> ok +6t [T 19.64 P 24.22 B 19.83]
t=104 A0 observe() -> ok +7t [T 19.61 P 24.17 B 19.82]
t=109 A1 observe() -> ok +5t [T 19.59 P 24.13 B 19.81]
t=115 A0 observe() -> ok +6t [T 19.57 P 24.08 B 19.80]
t=122 A1 observe() -> ok +7t [T 19.54 P 24.02 B 19.79]
t=129 A1 observe() -> ok +7t [T 19.52 P 23.97 B 19.78]
t=135 A0 observe() -> ok +6t [T 19.49 P 23.92 B 19.77]
t=141 A1 observe() -> ok +6t [T 19.47 P 23.87 B 19.76]
t=147 A0 observe() -> ok +6t [T 19.45 P 23.82 B 19.75]
t=153 A1 observe() -> ok +6t [T 19.43 P 23.78 B 19.74]
t=160 A0 observe() -> ok +7t [T 19.40 P 23.72 B 19.72]
t=167 A0 observe() -> ok +7t [T 19.37 P 23.66 B 19.71]
t=173 A1 observe() -> ok +6t [T 19.35 P 23.62 B 19.70]
t=180 A0 observe() -> ok +7t [T 19.33 P 23.56 B 19.69]
t=186 A1 observe() -> ok +6t [T 19.30 P 23.51 B 19.68]
t=193 A0 observe() -> ok +7t [T 19.28 P 23.46 B 19.67]
t=199 A1 observe() -> ok +6t [T 19.25 P 23.41 B 19.66]
t=205 A0 observe() -> ok +6t [T 19.23 P 23.36 B 19.65]
t=211 A1 observe() -> ok +6t [T 19.21 P 23.31 B 19.64]
t=217 A0 observe() -> ok +6t [T 19.19 P 23.26 B 19.63]
t=223 A0 observe() -> ok +6t [T 19.16 P 23.22 B 19.62]
t=229 A1 observe() -> ok +6t [T 19.14 P 23.17 B 19.61]
t=235 A1 gather(resource_type=CryoCrystal) -> started +6t STALE(arrival_bet,age=None) [T 19.12 P 23.11 B 19.59]
t=242 A0 observe() -> ok +6t [T 19.09 P 23.07 B 19.58]
t=251 A1 observe() -> ok +9t [T 19.06 P 22.99 B 19.57]
t=257 A1 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 19.03 P 22.94 B 19.56]
t=264 A0 observe() -> ok +6t [T 19.01 P 22.89 B 19.54]
t=270 A0 observe() -> ok +6t [T 18.99 P 22.84 B 19.53]
t=276 A0 observe() -> ok +6t [T 18.97 P 22.79 B 19.52]
t=282 A1 observe() -> ok +6t [T 18.94 P 22.75 B 19.51]
t=289 A0 observe() -> ok +7t [T 18.92 P 22.69 B 19.50]
t=295 A0 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 18.89 P 22.63 B 19.49]
t=302 A1 observe() -> ok +6t [T 18.87 P 22.59 B 19.48]
t=309 A0 observe() -> ok +7t [T 18.84 P 22.53 B 19.47]
t=316 A1 observe() -> ok +7t [T 18.82 P 22.47 B 19.46]
t=322 A0 observe() -> ok +6t [T 18.79 P 22.43 B 19.44]
t=328 A0 move_to(target_zone=0) -> pending +6t STALE(ended,age=None) [T 18.77 P 22.37 B 19.43]
t=334 A1 observe() -> ok +5t [T 18.75 P 22.33 B 19.42]
t=340 A0 observe() -> ok +6t [T 18.73 P 22.28 B 19.41]
t=346 A1 observe() -> ok +6t [T 18.70 P 22.23 B 19.40]
t=352 A0 observe() -> ok +6t [T 18.68 P 22.19 B 19.39]
t=360 A1 observe() -> ok +8t [T 18.65 P 22.12 B 19.38]
t=372 A0 observe() -> ok +12t [T 18.61 P 22.03 B 19.36]
t=378 A1 observe() -> ok +6t [T 18.58 P 21.98 B 19.35]
t=384 A0 observe() -> ok +6t [T 18.56 P 21.93 B 19.34]
t=392 A1 observe() -> ok +8t [T 18.53 P 21.87 B 19.32]
t=399 A0 observe() -> ok +7t [T 18.50 P 21.81 B 19.31]
t=406 A1 observe() -> ok +7t [T 18.48 P 21.75 B 19.30]
t=412 A0 observe() -> ok +6t [T 18.46 P 21.71 B 19.29]
t=420 A1 observe() -> ok +8t [T 18.43 P 21.64 B 19.28]
t=427 A0 observe() -> ok +7t [T 18.40 P 21.59 B 19.26]
t=434 A1 observe() -> ok +7t [T 18.37 P 21.53 B 19.25]
t=441 A1 observe() -> ok +7t [T 18.35 P 21.47 B 19.24]
t=449 A0 observe() -> ok +8t [T 18.32 P 21.41 B 19.23]
t=455 A1 observe() -> ok +6t [T 18.29 P 21.36 B 19.22]
t=474 A1 process(input_slot=0,station=0) -> started +19t STALE(arrival_bet,age=None) [T 18.22 P 21.20 B 19.18]
t=490 A0 observe() -> ok +15t [T 18.16 P 21.08 B 19.16]
t=512 A1 observe() -> ok +22t [T 18.08 P 20.91 B 19.12]
t=524 A1 deposit(target=0,slot=1) -> success +12t STALE(ended,age=None) [T 18.03 P 23.80 B 19.09]
t=535 A0 observe() -> ok +10t [T 17.99 P 23.72 B 19.08]
t=560 A0 observe() -> ok +25t [T 17.90 P 23.52 B 19.03]
t=572 A1 observe() -> ok +12t [T 17.86 P 23.43 B 19.01]
t=596 A0 observe() -> ok +24t [T 17.77 P 23.23 B 18.97]
t=614 A0 move_to(target_zone=0) -> success +18t STALE(ended,age=None) [T 17.69 P 23.08 B 18.94]
t=641 A1 observe() -> ok +26t [T 17.60 P 22.87 B 18.89]
t=685 A0 process(input_slot=0,station=0) -> started +44t STALE(arrival_bet,age=None) [T 17.43 P 22.52 B 18.82]
t=697 A1 observe() -> ok +11t [T 17.39 P 22.43 B 18.80]
t=704 A0 observe() -> ok +7t [T 17.36 P 22.37 B 18.79]
t=770 A1 observe() -> ok +66t [T 17.11 P 21.84 B 18.67]
t=821 A0 observe() -> ok +51t [T 16.92 P 21.44 B 18.58]
t=829 A0 deposit(target=0,slot=1) -> success +8t STALE(ended,age=None) [T 19.89 P 21.36 B 18.57]
t=846 A1 observe() -> ok +16t [T 19.83 P 21.24 B 18.54]
t=864 A0 observe() -> ok +18t [T 19.76 P 21.09 B 18.51]
t=942 A0 move_to(target_zone=1) -> pending +78t STALE(ended,age=None) [T 19.46 P 20.46 B 18.37]
t=999 A1 observe() -> ok +56t [T 19.25 P 20.01 B 18.28]
t=1032 A1 move_to(target_zone=2) -> pending +33t STALE(ended,age=None) [T 19.13 P 19.74 B 18.22]
