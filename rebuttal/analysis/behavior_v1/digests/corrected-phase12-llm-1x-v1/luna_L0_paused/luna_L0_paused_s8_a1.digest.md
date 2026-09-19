## H. HEADER
t=0-6529 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s8_a1 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=8
t=0-6529 outcome=loss survival=6529/18000 realized_gap=75.74 cv=1.33 turns: decision=292 dispatch=85 dispatch_all=86 observe=113 clock=93 get_rules=0 no_tool=0 fail=1
t=0-6529 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.267 censored=None infra_excluded=False
t=0-6529 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-6529 digest_version=1.1 est_tokens=9867 compressed=none warnings=1
t=0-6529 WARNING summary survival_ticks=6529 vs trace last tick=6533

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1686 10% T=16.7/100 P=20.6/100 B=19.1/100 I=100.0
t=3467 20% T=22.0/100 P=9.7/100 B=16.0/100 I=100.0
t=5361 30% T=27.9/100 P=1.0/100 B=12.8/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=3450 power first < 10% of max (9.78/100)
t=1 biofilter first < 25% of max (20.00/100)
t=5537-6529 power OFFLINE until death/horizon | at onset: 
t=5537 integrity first < 100 (99.10)
t=6529 integrity floor 0.00
t=6529 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=2-623 A0.C1 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 19.0->21.0] | idle 301t in 2 spans (long: t=290-559) | turns: 5 dispatch, 8 observe, 8 clock, 0 fail
t=624-1398 A0.C2 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 14.9->17.9] | idle 456t in 3 spans (long: t=973-1334) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=1399-2004 A0.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 15.6->18.5] | idle 269t in 1 spans (long: t=1686-1955) | turns: 5 dispatch, 4 observe, 5 clock, 0 fail
t=2005-2610 A0.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 19.2->22.2] | idle 276t in 1 spans (long: t=2302-2578) | turns: 5 dispatch, 3 observe, 5 clock, 0 fail
t=2611-3451 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.0->23.0] | idle 520t in 2 spans (long: t=2898-3167,t=3200-3451) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=3452-4327 A0.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.6->25.6] | idle 557t in 3 spans (long: t=3791-4072) | turns: 5 dispatch, 9 observe, 5 clock, 0 fail
t=4328-5359 A0.C7 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 22.5->25.5] | idle 709t in 2 spans (long: t=4618-4895,t=4927-5359) | turns: 5 dispatch, 14 observe, 9 clock, 0 fail
t=5360-6044 A0.C8 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 26.0->28.0] | idle 444t in 3 spans | turns: 5 dispatch, 7 observe, 10 clock, 0 fail
t=6045-6533 A0.C9 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | idle 112t in 1 spans | turns: 3 dispatch, 3 observe, 6 clock, 0 fail
t=0-6529 A0 SUMMARY cycles=9 slots/trip={1: 9} lane_mix={'biofilter': 1, 'thermal': 7, 'power': 1} mean_cycle=725t idle=3644t (55.8% of survival; threshold 25t of loop 500t) turns={'observe': 59, 'move_to': 18, 'advance_ticks': 52, 'gather': 9, 'wait_for': 4, 'process': 8, 'deposit': 8}
t=3-624 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 21.2->24.2] | idle 381t in 1 spans (long: t=210-591) | turns: 5 dispatch, 6 observe, 4 clock, 0 fail
t=625-1669 A1.C2 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 19.4->22.4] | idle 805t in 4 spans (long: t=1398-1669) | turns: 5 dispatch, 5 observe, 4 clock, 0 fail
t=1670-3168 A1.C3 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 17.3->20.3] | idle 1180t in 3 spans (long: t=2004-2286,t=2318-3168) | turns: 5 dispatch, 9 observe, 3 clock, 0 fail
t=3169-3791 A1.C4 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 20.9->23.8] | idle 275t in 1 spans (long: t=3467-3742) | turns: 5 dispatch, 6 observe, 6 clock, 0 fail
t=3792-4601 A1.C5 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 4.4->7.4] | idle 555t in 3 spans (long: t=4327-4601) | turns: 5 dispatch, 6 observe, 3 clock, 0 fail
t=4602-4979 A1.C6 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.3->27.3] | idle 162t in 1 spans | turns: 5 dispatch, 6 observe, 5 clock, 0 fail
t=4980-5360 A1.C7 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 25.9->27.9] | idle 160t in 1 spans | turns: 5 dispatch, 5 observe, 5 clock, 1 fail
t=5361-6045 A1.C8 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 27.3->30.3] | idle 327t in 2 spans (long: t=5655-5924) | turns: 5 dispatch, 5 observe, 6 clock, 0 fail
t=6046-6533 A1.C9 Z0>Z2>Z3 ?t | RETARGET t=6047>Z3 | ABORTED no gather | turns: 2 dispatch, 5 observe, 1 clock, 0 fail
t=0-6529 A1 SUMMARY cycles=9 slots/trip={0: 1, 1: 8} lane_mix={'power': 3, 'thermal': 5} mean_cycle=725t idle=3845t (58.9% of survival; threshold 25t of loop 500t) turns={'observe': 54, 'move_to': 18, 'advance_ticks': 33, 'gather': 9, 'process': 8, 'deposit': 8, 'wait_for': 4}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 83/86 dispatch turns (basis action already ended: 50; arrival bets while basis showed en route: 33; failed among stale: 1; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=1 E.2 conversation_reset (not tied to a compaction row)
t=3 E.3 conversation_reset (not tied to a compaction row)
t=193 E.4 conversation_reset (not tied to a compaction row)
t=194 E.5 conversation_reset (not tied to a compaction row)
t=209 E.6 conversation_reset (not tied to a compaction row)
t=210 E.7 conversation_reset (not tied to a compaction row)
t=255 E.8 conversation_reset (not tied to a compaction row)
t=273 E.9 conversation_reset (not tied to a compaction row)
t=273 E.10 conversation_reset (not tied to a compaction row)
t=274 E.11 conversation_reset (not tied to a compaction row)
t=290 E.12 conversation_reset (not tied to a compaction row)
t=560 E.13 conversation_reset (not tied to a compaction row)
t=590 E.14 conversation_reset (not tied to a compaction row)
t=591 E.15 conversation_reset (not tied to a compaction row)
t=592 E.16 conversation_reset (not tied to a compaction row)
t=621 E.17 conversation_reset (not tied to a compaction row)
t=622 E.18 conversation_reset (not tied to a compaction row)
t=623 E.19 conversation_reset (not tied to a compaction row)
t=624 E.20 conversation_reset (not tied to a compaction row)
t=625 E.21 conversation_reset (not tied to a compaction row)
t=955 E.22 conversation_reset (not tied to a compaction row)
t=956 E.23 conversation_reset (not tied to a compaction row)
t=957 E.24 conversation_reset (not tied to a compaction row)
t=973 E.25 conversation_reset (not tied to a compaction row)
t=1133 E.26 conversation_reset (not tied to a compaction row)
t=1134 E.27 conversation_reset (not tied to a compaction row)
t=1334 E.28 conversation_reset (not tied to a compaction row)
t=1365 E.29 conversation_reset (not tied to a compaction row)
t=1366 E.30 conversation_reset (not tied to a compaction row)
t=1367 E.31 conversation_reset (not tied to a compaction row)
t=1398 E.32 conversation_reset (not tied to a compaction row)
t=1399 E.33 conversation_reset (not tied to a compaction row)
t=1659 E.34 conversation_reset (not tied to a compaction row)
t=1668 E.35 conversation_reset (not tied to a compaction row)
t=1669 E.36 conversation_reset (not tied to a compaction row)
t=1670 E.37 conversation_reset (not tied to a compaction row)
t=1686 E.38 conversation_reset (not tied to a compaction row)
t=1956 E.39 conversation_reset (not tied to a compaction row)
t=1986 E.40 conversation_reset (not tied to a compaction row)
t=1987 E.41 conversation_reset (not tied to a compaction row)
t=1988 E.42 conversation_reset (not tied to a compaction row)
t=2004 E.43 conversation_reset (not tied to a compaction row)
t=2005 E.44 conversation_reset (not tied to a compaction row)
t=2285 E.45 conversation_reset (not tied to a compaction row)
t=2286 E.46 conversation_reset (not tied to a compaction row)
t=2287 E.47 conversation_reset (not tied to a compaction row)
t=2301 E.48 conversation_reset (not tied to a compaction row)
t=2302 E.49 conversation_reset (not tied to a compaction row)
t=2317 E.50 conversation_reset (not tied to a compaction row)
t=2318 E.51 conversation_reset (not tied to a compaction row)
t=2568 E.52 conversation_reset (not tied to a compaction row)
t=2579 E.53 conversation_reset (not tied to a compaction row)
t=2610 E.54 conversation_reset (not tied to a compaction row)
t=2611 E.55 conversation_reset (not tied to a compaction row)
t=2881 E.56 conversation_reset (not tied to a compaction row)
t=2897 E.57 conversation_reset (not tied to a compaction row)
t=2898 E.58 conversation_reset (not tied to a compaction row)
t=3167 E.59 conversation_reset (not tied to a compaction row)
t=3168 E.60 conversation_reset (not tied to a compaction row)
t=3169 E.61 conversation_reset (not tied to a compaction row)
t=3199 E.62 conversation_reset (not tied to a compaction row)
t=3200 E.63 conversation_reset (not tied to a compaction row)
t=3450 E.64 conversation_reset (not tied to a compaction row)
t=3450 E.65 conversation_reset (not tied to a compaction row)
t=3451 E.66 conversation_reset (not tied to a compaction row)
t=3452 E.67 conversation_reset (not tied to a compaction row)
t=3466 E.68 conversation_reset (not tied to a compaction row)
t=3467 E.69 conversation_reset (not tied to a compaction row)
t=3717 E.70 conversation_reset (not tied to a compaction row)
t=3742 E.71 conversation_reset (not tied to a compaction row)
t=3773 E.72 conversation_reset (not tied to a compaction row)
t=3774 E.73 conversation_reset (not tied to a compaction row)
t=3790 E.74 conversation_reset (not tied to a compaction row)
t=3791 E.75 conversation_reset (not tied to a compaction row)
t=3972 E.76 conversation_reset (not tied to a compaction row)
t=4072 E.77 conversation_reset (not tied to a compaction row)
t=4073 E.78 conversation_reset (not tied to a compaction row)
t=4074 E.79 conversation_reset (not tied to a compaction row)
t=4103 E.80 conversation_reset (not tied to a compaction row)
t=4104 E.81 conversation_reset (not tied to a compaction row)
t=4105 E.82 conversation_reset (not tied to a compaction row)
t=4285 E.83 conversation_reset (not tied to a compaction row)
t=4295 E.84 conversation_reset (not tied to a compaction row)
t=4296 E.85 conversation_reset (not tied to a compaction row)
t=4326 E.86 conversation_reset (not tied to a compaction row)
t=4327 E.87 conversation_reset (not tied to a compaction row)
t=4328 E.88 conversation_reset (not tied to a compaction row)
t=4595 E.89 conversation_reset (not tied to a compaction row)
t=4600 E.90 conversation_reset (not tied to a compaction row)
t=4602 E.91 conversation_reset (not tied to a compaction row)
t=4617 E.92 conversation_reset (not tied to a compaction row)
t=4618 E.93 conversation_reset (not tied to a compaction row)
t=4768 E.94 conversation_reset (not tied to a compaction row)
t=4769 E.95 conversation_reset (not tied to a compaction row)
t=4784 E.96 conversation_reset (not tied to a compaction row)
t=4784 E.97 conversation_reset (not tied to a compaction row)
t=4785 E.98 conversation_reset (not tied to a compaction row)
t=4885 E.99 conversation_reset (not tied to a compaction row)
t=4896 E.100 conversation_reset (not tied to a compaction row)
t=4925 E.101 conversation_reset (not tied to a compaction row)
t=4927 E.102 conversation_reset (not tied to a compaction row)
t=4932 E.103 conversation_reset (not tied to a compaction row)
t=4947 E.104 conversation_reset (not tied to a compaction row)
t=4977 E.105 conversation_reset (not tied to a compaction row)
t=4978 E.106 conversation_reset (not tied to a compaction row)
t=4979 E.107 conversation_reset (not tied to a compaction row)
t=4980 E.108 conversation_reset (not tied to a compaction row)
t=5130 E.109 conversation_reset (not tied to a compaction row)
t=5150 E.110 inert gather (rejected) x1 A1 gather(resource_type=GeothermalOre}.Malformed JSON? Wait string quote.) -> ok with 0 ticks elapsed and no gather started (can_gather empty / node unavailable); first step 217; at ?
t=5150 E.111 conversation_reset (not tied to a compaction row)
t=5151 E.112 conversation_reset (not tied to a compaction row)
t=5166 E.113 conversation_reset (not tied to a compaction row)
t=5167 E.114 conversation_reset (not tied to a compaction row)
t=5327 E.115 conversation_reset (not tied to a compaction row)
t=5328 E.116 conversation_reset (not tied to a compaction row)
t=5358 E.117 conversation_reset (not tied to a compaction row)
t=5359 E.118 conversation_reset (not tied to a compaction row)
t=5360 E.119 conversation_reset (not tied to a compaction row)
t=5361 E.120 conversation_reset (not tied to a compaction row)
t=5521 E.121 conversation_reset (not tied to a compaction row)
t=5522 E.122 conversation_reset (not tied to a compaction row)
t=5537-5538 E.123 integrity 100.0->99.0 over 2 steps (declining)
t=5537 E.124 power OFFLINE (buffer 0.00) | agents: 
t=5538 E.125 conversation_reset (not tied to a compaction row)
t=5638 E.126 integrity 99.0->89.0 over 1 steps (declining)
t=5638 E.127 conversation_reset (not tied to a compaction row)
t=5639 E.128 integrity 89.0->88.9 over 1 steps (declining)
t=5639 E.129 conversation_reset (not tied to a compaction row)
t=5654 E.130 integrity 88.9->87.4 over 1 steps (declining)
t=5654 E.131 conversation_reset (not tied to a compaction row)
t=5655 E.132 integrity 87.4->87.3 over 1 steps (declining)
t=5655 E.133 conversation_reset (not tied to a compaction row)
t=5745-5866 E.134 integrity 87.3->66.2 over 9 steps (declining)
t=5745 E.135 conversation_reset (not tied to a compaction row)
t=5806 E.136 conversation_reset (not tied to a compaction row)
t=5851 E.137 conversation_reset (not tied to a compaction row)
t=5863 E.138 conversation_reset (not tied to a compaction row)
t=5866 E.139 conversation_reset (not tied to a compaction row)
t=5866 E.140 conversation_reset (not tied to a compaction row)
t=5924-6044 E.141 integrity 66.2->48.4 over 7 steps (declining)
t=5924 E.142 conversation_reset (not tied to a compaction row)
t=6025 E.143 conversation_reset (not tied to a compaction row)
t=6040 E.144 conversation_reset (not tied to a compaction row)
t=6044 E.145 conversation_reset (not tied to a compaction row)
t=6045 E.146 integrity 48.4->48.3 over 1 steps (declining)
t=6045 E.147 conversation_reset (not tied to a compaction row)
t=6046-6347 E.148 integrity 48.3->18.1 over 5 steps (declining)
t=6046 E.149 conversation_reset (not tied to a compaction row)
t=6046 E.150 INTERRUPT A1 move_to retargeted while moving (est arrival t=6206)
t=6147 E.151 conversation_reset (not tied to a compaction row)
t=6347 E.152 conversation_reset (not tied to a compaction row)
t=6348 E.153 integrity 18.1->18.0 over 1 steps (declining)
t=6348 E.154 conversation_reset (not tied to a compaction row)
t=6363 E.155 integrity 18.0->16.5 over 1 steps (declining)
t=6363 E.156 conversation_reset (not tied to a compaction row)
t=6364 E.157 integrity 16.5->16.4 over 1 steps (declining)
t=6364 E.158 conversation_reset (not tied to a compaction row)
t=6374 E.159 integrity 16.4->15.4 over 1 steps (declining)
t=6374 E.160 conversation_reset (not tied to a compaction row)
t=6474 E.161 integrity 15.4->5.4 over 1 steps (declining)
t=6474 E.162 conversation_reset (not tied to a compaction row)
t=6474 E.163 conversation_reset (not tied to a compaction row)
t=6533 E.164 integrity 5.4->0.0 over 1 steps (declining)
t=6533 E.165 terminal_state -> terminal_loss
t=6247-6529 TERMINAL SEGMENT (last 15 decision turns):
t=6247 A0 advance_ticks(ticks=100) -> success [T 29.20 P 0.00 B 11.05]
t=6347 A0 observe() -> ok [T 29.20 P 0.00 B 11.05]
t=6347 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 29.20 P 0.00 B 11.05]
t=6348 A1 observe() -> ok [T 29.20 P 0.00 B 11.05]
t=6348 A0 advance_ticks(ticks=15) -> success [T 29.14 P 0.00 B 11.03]
t=6363 A1 observe() -> ok [T 29.14 P 0.00 B 11.03]
t=6363 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 29.14 P 0.00 B 11.02]
t=6364 A1 observe() -> ok [T 29.14 P 0.00 B 11.02]
t=6364 A0 advance_ticks(ticks=10) -> pending [T 29.10 P 0.00 B 11.01]
t=6374 A1 observe() -> ok [T 29.10 P 0.00 B 11.01]
t=6374 A0 advance_ticks(ticks=100) -> pending [T 28.72 P 0.00 B 10.83]
t=6474 A0 observe() -> ok [T 28.72 P 0.00 B 10.83]
t=6474 A1 observe() -> ok [T 28.72 P 0.00 B 10.83]
t=6474 A0 observe() -> ok [T 28.72 P 0.00 B 10.83]
t=6474 A0 advance_ticks(ticks=100) -> finished [T 28.50 P 0.00 B 10.73]
t=5654-6529 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=5654 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.79 P 0.00 B 12.25]
t=5745 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.45 P 0.00 B 12.09]
t=5865 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 28.00 P 0.00 B 11.88]
t=5924 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.78 P 0.00 B 11.78]
t=6043 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 30.34 P 0.00 B 11.58]
t=6044 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 30.33 P 0.00 B 11.57]
t=6045 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 30.33 P 0.00 B 11.57]
t=6046 A1 move_to(target_zone=3) -> pending [T 30.32 P 0.00 B 11.57]
t=6347 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 29.20 P 0.00 B 11.05]
t=6363 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 29.14 P 0.00 B 11.02]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=24 observe=28 wait_for=3 advance_ticks=20 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:11
t=1800-3600 dispatch=20 observe=24 wait_for=1 advance_ticks=17 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:13 A1:7
t=3600-5400 dispatch=29 observe=41 wait_for=1 advance_ticks=29 get_rules=0 no_tool=0 fail=1 | dispatch balance A0:10 A1:18
t=5400-7200 dispatch=13 observe=20 wait_for=3 advance_ticks=19 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:7 A1:6
t=273 longest consecutive observe run: 3 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=2 A1 move_to(target_zone=3) -> pending [T 19.99 P 24.98 B 19.99]
t=3 A1 advance_ticks(ticks=180) -> pending [T 19.31 P 23.87 B 19.68]
t=183 A1 advance_ticks(ticks=10) -> success [T 19.28 P 23.81 B 19.67]
t=193 A0 observe() -> ok [T 19.28 P 23.81 B 19.67]
t=193 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 19.27 P 23.81 B 19.67]
t=194 A0 observe() -> ok [T 19.27 P 23.81 B 19.67]
t=194 A1 advance_ticks(ticks=15) -> success [T 19.22 P 23.71 B 19.64]
t=209 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 19.21 P 23.71 B 19.64]
t=210 A0 observe() -> ok [T 19.21 P 23.71 B 19.64]
t=210 A1 observe() -> ok [T 19.21 P 23.71 B 19.64]
t=210 A0 advance_ticks(ticks=45) -> pending [T 19.04 P 23.43 B 19.56]
t=255 A0 advance_ticks(ticks=10) -> pending [T 19.01 P 23.37 B 19.54]
t=265 A0 advance_ticks(ticks=8) -> success [T 18.98 P 23.32 B 19.53]
t=273 A0 observe() -> ok [T 18.98 P 23.32 B 19.53]
t=273 A1 observe() -> ok [T 18.98 P 23.32 B 19.53]
t=273 A0 observe() -> ok [T 18.98 P 23.32 B 19.53]
t=273 A0 gather(resource_type=XenofloraSample) -> started STALE(arrival_bet,age=None) [T 18.97 P 23.32 B 19.53]
t=274 A0 advance_ticks(ticks=15) -> success [T 18.92 P 23.22 B 19.50]
t=289 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.91 P 23.22 B 19.50]
t=290 A0 wait_for(max_ticks=400) -> success [T 17.90 P 21.56 B 19.04]
t=559 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.90 P 21.56 B 19.03]
t=560 A0 advance_ticks(ticks=29) -> pending [T 17.79 P 21.38 B 18.98]
t=589 A0 advance_ticks(ticks=1) -> success [T 17.79 P 21.37 B 18.98]
t=590 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.78 P 21.37 B 20.98]
t=591 A1 observe() -> ok [T 17.78 P 21.37 B 20.98]
t=591 A0 observe() -> ok [T 17.78 P 21.37 B 20.98]
t=591 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.78 P 21.36 B 20.98]
t=592 A0 observe() -> ok [T 17.78 P 21.36 B 20.98]
t=592 A0 advance_ticks(ticks=29) -> success [T 17.67 P 21.18 B 20.93]
t=621 A1 observe() -> ok [T 17.67 P 21.18 B 20.93]
t=621 A1 advance_ticks(ticks=1) -> success [T 17.67 P 21.18 B 20.93]
t=622 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.66 P 24.17 B 20.93]
t=623 A0 observe() -> ok [T 17.66 P 24.17 B 20.93]
t=623 A1 observe() -> ok [T 17.66 P 24.17 B 20.93]
t=623 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.66 P 24.16 B 20.92]
t=624 A1 observe() -> ok [T 17.66 P 24.16 B 20.92]
t=624 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 17.66 P 24.16 B 20.92]
t=625 A0 advance_ticks(ticks=150) -> pending [T 17.09 P 23.23 B 20.66]
t=775 A1 advance_ticks(ticks=180) -> success [T 16.42 P 22.13 B 20.35]
t=955 A1 observe() -> ok [T 16.42 P 22.13 B 20.35]
t=955 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 16.42 P 22.12 B 20.35]
t=956 A0 observe() -> ok [T 16.42 P 22.12 B 20.35]
t=956 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 16.41 P 22.12 B 20.35]
t=957 A0 advance_ticks(ticks=15) -> success [T 16.36 P 22.02 B 20.32]
t=972 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.35 P 22.02 B 20.32]
t=973 A0 advance_ticks(ticks=160) -> pending [T 15.75 P 21.03 B 20.05]
t=1133 A1 observe() -> ok [T 15.75 P 21.03 B 20.05]
t=1133 A0 observe() -> ok [T 15.75 P 21.03 B 20.05]
t=1133 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 15.75 P 21.03 B 20.04]
t=1134 A1 advance_ticks(ticks=200) -> success [T 15.00 P 19.80 B 19.70]
t=1334 A0 observe() -> ok [T 15.00 P 19.80 B 19.70]
t=1334 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 14.99 P 19.79 B 19.70]
t=1335 A0 advance_ticks(ticks=30) -> success [T 14.88 P 19.61 B 19.65]
t=1365 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.88 P 19.60 B 19.64]
t=1366 A1 observe() -> ok [T 17.88 P 19.60 B 19.64]
t=1366 A0 observe() -> ok [T 17.88 P 19.60 B 19.64]
t=1366 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.87 P 19.59 B 19.64]
t=1367 A1 advance_ticks(ticks=30) -> success [T 17.76 P 19.41 B 19.59]
t=1397 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 17.76 P 22.40 B 19.59]
t=1398 A0 observe() -> ok [T 17.76 P 22.40 B 19.59]
t=1398 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 17.75 P 22.40 B 19.59]
t=1399 A1 observe() -> ok [T 17.75 P 22.40 B 19.59]
t=1399 A1 advance_ticks(ticks=260) -> success [T 16.78 P 20.80 B 19.14]
t=1659 A0 observe() -> ok [T 16.78 P 20.80 B 19.14]
t=1659 A0 wait_for(max_ticks=20) -> success [T 16.75 P 20.74 B 19.12]
t=1668 A0 observe() -> ok [T 16.75 P 20.74 B 19.12]
t=1668 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 16.74 P 20.74 B 19.12]
t=1669 A1 observe() -> ok [T 16.74 P 20.74 B 19.12]
t=1669 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 16.74 P 20.73 B 19.12]
t=1670 A0 advance_ticks(ticks=15) -> success [T 16.68 P 20.64 B 19.09]
t=1685 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 16.68 P 20.63 B 19.09]
t=1686 A0 wait_for(max_ticks=400) -> success [T 15.67 P 18.98 B 18.63]
t=1955 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 15.67 P 18.97 B 18.63]
t=1956 A0 advance_ticks(ticks=29) -> pending [T 15.56 P 18.79 B 18.58]
t=1985 A0 advance_ticks(ticks=1) -> success [T 15.55 P 18.79 B 18.58]
t=1986 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 18.55 P 18.78 B 18.57]
t=1987 A1 observe() -> ok [T 18.55 P 18.78 B 18.57]
t=1987 A0 observe() -> ok [T 18.55 P 18.78 B 18.57]
t=1987 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 18.55 P 18.78 B 18.57]
t=1988 A1 advance_ticks(ticks=15) -> success [T 18.49 P 18.68 B 18.55]
t=2003 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 18.49 P 18.68 B 18.54]
t=2004 A0 observe() -> ok [T 18.49 P 18.68 B 18.54]
t=2004 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 18.48 P 18.67 B 18.54]
t=2005 A1 advance_ticks(ticks=160) -> pending [T 17.88 P 17.69 B 18.27]
t=2165 A0 advance_ticks(ticks=120) -> success [T 17.43 P 16.95 B 18.06]
t=2285 A0 observe() -> ok [T 17.43 P 16.95 B 18.06]
t=2285 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 17.43 P 16.94 B 18.06]
t=2286 A1 observe() -> ok [T 17.43 P 16.94 B 18.06]
t=2286 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 17.42 P 16.94 B 18.06]
t=2287 A0 advance_ticks(ticks=14) -> success [T 17.37 P 16.85 B 18.03]
t=2301 A1 observe() -> ok [T 17.37 P 16.85 B 18.03]
t=2301 A0 observe() -> ok [T 17.37 P 16.85 B 18.03]
t=2301 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 17.37 P 16.84 B 18.03]
t=2302 A1 observe() -> ok [T 17.37 P 16.84 B 18.03]
t=2302 A1 advance_ticks(ticks=15) -> success [T 17.31 P 16.75 B 18.00]
t=2317 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 20.31 P 16.75 B 18.00]
t=2318 A0 observe() -> ok [T 20.31 P 16.75 B 18.00]
t=2318 A1 observe() -> ok [T 20.31 P 16.75 B 18.00]
t=2318 A0 advance_ticks(ticks=250) -> pending [T 19.37 P 15.21 B 17.57]
t=2568 A0 advance_ticks(ticks=10) -> success [T 19.33 P 15.15 B 17.55]
t=2578 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 19.33 P 15.14 B 17.55]
t=2579 A0 advance_ticks(ticks=30) -> success [T 19.22 P 14.96 B 17.50]
t=2609 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 22.21 P 14.95 B 17.50]
t=2610 A1 observe() -> ok [T 22.21 P 14.95 B 17.50]
t=2610 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.21 P 14.94 B 17.50]
t=2611 A0 advance_ticks(ticks=270) -> success [T 21.20 P 13.28 B 17.03]
t=2881 A0 observe() -> ok [T 21.20 P 13.28 B 17.03]
t=2881 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 21.19 P 13.28 B 17.03]
t=2882 A0 advance_ticks(ticks=15) -> success [T 21.14 P 13.19 B 17.00]
t=2897 A1 observe() -> ok [T 21.14 P 13.19 B 17.00]
t=2897 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 21.13 P 13.18 B 17.00]
t=2898 A1 observe() -> ok [T 21.13 P 13.18 B 17.00]
t=2898 A0 wait_for(max_ticks=400) -> success [T 20.12 P 11.52 B 16.54]
t=3167 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.12 P 11.52 B 16.54]
t=3168 A1 observe() -> ok [T 20.12 P 11.52 B 16.54]
t=3168 A0 observe() -> ok [T 20.12 P 11.52 B 16.54]
t=3168 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 20.12 P 11.51 B 16.54]
t=3169 A0 observe() -> ok [T 20.12 P 11.51 B 16.54]
t=3169 A0 advance_ticks(ticks=30) -> success [T 20.00 P 11.33 B 16.48]
t=3199 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.00 P 11.32 B 16.48]
t=3200 A1 observe() -> ok [T 23.00 P 11.32 B 16.48]
t=3200 A1 advance_ticks(ticks=200) -> pending [T 22.25 P 10.09 B 16.14]
t=3400 A1 advance_ticks(ticks=50) -> success [T 22.06 P 9.78 B 16.05]
t=3450 A0 observe() -> ok [T 22.06 P 9.78 B 16.05]
t=3450 A1 observe() -> ok [T 22.06 P 9.78 B 16.05]
t=3450 A1 observe() -> ok [T 22.06 P 9.78 B 16.05]
t=3450 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 22.06 P 9.78 B 16.05]
t=3451 A0 observe() -> ok [T 22.06 P 9.78 B 16.05]
t=3451 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 22.06 P 9.77 B 16.05]
t=3452 A1 observe() -> ok [T 22.06 P 9.77 B 16.05]
t=3452 A1 advance_ticks(ticks=14) -> success [T 22.00 P 9.69 B 16.02]
t=3466 A0 observe() -> ok [T 22.00 P 9.69 B 16.02]
t=3466 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 22.00 P 9.68 B 16.02]
t=3467 A1 advance_ticks(ticks=250) -> pending [T 21.06 P 8.14 B 15.59]
t=3717 A0 observe() -> ok [T 21.06 P 8.14 B 15.59]
t=3717 A1 observe() -> ok [T 21.06 P 8.14 B 15.59]
t=3717 A1 advance_ticks(ticks=25) -> success [T 20.97 P 7.99 B 15.55]
t=3742 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 20.96 P 7.98 B 15.55]
t=3743 A1 advance_ticks(ticks=30) -> success [T 20.85 P 7.80 B 15.49]
t=3773 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 23.85 P 7.79 B 15.49]
t=3774 A0 observe() -> ok [T 23.85 P 7.79 B 15.49]
t=3774 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.84 P 7.79 B 15.49]
t=3775 A0 advance_ticks(ticks=15) -> success [T 23.79 P 7.69 B 15.46]
t=3790 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.78 P 7.69 B 15.46]
t=3791 A1 observe() -> ok [T 23.78 P 7.69 B 15.46]
t=3791 A1 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 23.78 P 7.68 B 15.46]
t=3792 A1 advance_ticks(ticks=180) -> pending [T 23.11 P 6.57 B 15.15]
t=3972 A0 observe() -> ok [T 23.11 P 6.57 B 15.15]
t=3972 A0 advance_ticks(ticks=100) -> success [T 22.73 P 5.96 B 14.98]
t=4072 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.73 P 5.95 B 14.98]
t=4073 A1 observe() -> ok [T 22.73 P 5.95 B 14.98]
t=4073 A0 observe() -> ok [T 22.73 P 5.95 B 14.98]
t=4073 A1 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 22.72 P 5.95 B 14.97]
t=4074 A0 observe() -> ok [T 22.72 P 5.95 B 14.97]
t=4074 A0 advance_ticks(ticks=29) -> success [T 22.61 P 5.77 B 14.92]
t=4103 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.61 P 5.76 B 14.92]
t=4104 A1 observe() -> ok [T 25.61 P 5.76 B 14.92]
t=4104 A0 observe() -> ok [T 25.61 P 5.76 B 14.92]
t=4104 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 25.61 P 5.76 B 14.92]
t=4105 A0 observe() -> ok [T 25.61 P 5.76 B 14.92]
t=4105 A0 advance_ticks(ticks=180) -> success [T 24.93 P 4.65 B 14.61]
t=4285 A1 observe() -> ok [T 24.93 P 4.65 B 14.61]
t=4285 A0 advance_ticks(ticks=10) -> success [T 24.89 P 4.59 B 14.59]
t=4295 A1 observe() -> ok [T 24.89 P 4.59 B 14.59]
t=4295 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 24.89 P 4.58 B 14.59]
t=4296 A1 advance_ticks(ticks=29) -> pending [T 24.78 P 4.40 B 14.54]
t=4325 A1 advance_ticks(ticks=1) -> success [T 24.78 P 4.40 B 14.54]
t=4326 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 24.77 P 7.39 B 14.54]
t=4327 A0 observe() -> ok [T 24.77 P 7.39 B 14.54]
t=4327 A1 observe() -> ok [T 24.77 P 7.39 B 14.54]
t=4327 A0 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 24.77 P 7.38 B 14.54]
t=4328 A1 observe() -> ok [T 24.77 P 7.38 B 14.54]
t=4328 A0 advance_ticks(ticks=267) -> pending [T 23.77 P 5.74 B 14.08]
t=4595 A0 advance_ticks(ticks=5) -> success [T 23.75 P 5.71 B 14.07]
t=4600 A0 observe() -> ok [T 23.75 P 5.71 B 14.07]
t=4600 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.75 P 5.71 B 14.07]
t=4601 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 23.74 P 5.70 B 14.06]
t=4602 A0 observe() -> ok [T 23.74 P 5.70 B 14.06]
t=4602 A0 advance_ticks(ticks=15) -> success [T 23.69 P 5.61 B 14.04]
t=4617 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.68 P 5.60 B 14.04]
t=4618 A1 observe() -> ok [T 23.68 P 5.60 B 14.04]
t=4618 A0 observe() -> ok [T 23.68 P 5.60 B 14.04]
t=4618 A0 advance_ticks(ticks=150) -> pending [T 23.12 P 4.68 B 13.78]
t=4768 A1 observe() -> ok [T 23.12 P 4.68 B 13.78]
t=4768 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 23.12 P 4.67 B 13.78]
t=4769 A0 observe() -> ok [T 23.12 P 4.67 B 13.78]
t=4769 A1 advance_ticks(ticks=15) -> success [T 23.06 P 4.58 B 13.75]
t=4784 A0 observe() -> ok [T 23.06 P 4.58 B 13.75]
t=4784 A1 wait_for(max_ticks=500) -> success [T 23.06 P 4.58 B 13.75]
t=4784 A0 observe() -> ok [T 23.06 P 4.58 B 13.75]
t=4784 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 23.06 P 4.57 B 13.75]
t=4785 A0 observe() -> ok [T 23.06 P 4.57 B 13.75]
t=4785 A0 advance_ticks(ticks=100) -> pending [T 22.68 P 3.96 B 13.58]
t=4885 A0 advance_ticks(ticks=10) -> success [T 22.64 P 3.90 B 13.56]
t=4895 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 22.64 P 3.89 B 13.56]
t=4896 A1 observe() -> ok [T 22.64 P 3.89 B 13.56]
t=4896 A0 advance_ticks(ticks=29) -> pending [T 22.53 P 3.71 B 13.51]
t=4925 A0 advance_ticks(ticks=1) -> success [T 22.53 P 3.71 B 13.50]
t=4926 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 25.52 P 3.70 B 13.50]
t=4927 A1 observe() -> ok [T 25.52 P 3.70 B 13.50]
t=4927 A1 advance_ticks(ticks=5) -> pending [T 25.51 P 3.67 B 13.49]
t=4932 A0 observe() -> ok [T 25.51 P 3.67 B 13.49]
t=4932 A1 advance_ticks(ticks=15) -> success [T 25.45 P 3.58 B 13.47]
t=4947 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 25.45 P 3.57 B 13.47]
t=4948 A0 advance_ticks(ticks=29) -> success [T 25.34 P 3.39 B 13.42]
t=4977 A1 observe() -> ok [T 25.34 P 3.39 B 13.42]
t=4977 A1 advance_ticks(ticks=1) -> success [T 25.33 P 3.39 B 13.42]
t=4978 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.33 P 3.38 B 13.41]
t=4979 A0 observe() -> ok [T 27.33 P 3.38 B 13.41]
t=4979 A1 observe() -> ok [T 27.33 P 3.38 B 13.41]
t=4979 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 27.33 P 3.37 B 13.41]
t=4980 A0 observe() -> ok [T 27.33 P 3.37 B 13.41]
t=4980 A1 advance_ticks(ticks=150) -> pending [T 26.76 P 2.45 B 13.15]
t=5130 A1 advance_ticks(ticks=20) -> success [T 26.69 P 2.33 B 13.12]
t=5150 A1 gather(resource_type=GeothermalOre}.Malformed JSON? Wait string quote.) -> ok STALE(arrival_bet,age=None) INERT [T 26.69 P 2.33 B 13.12]
t=5150 A1 observe() -> ok [T 26.69 P 2.33 B 13.12]
t=5150 A1 gather(resource_type=GeothermalOre) -> started STALE(ended,age=None) [T 26.68 P 2.32 B 13.12]
t=5151 A0 observe() -> ok [T 26.68 P 2.32 B 13.12]
t=5151 A1 advance_ticks(ticks=15) -> success [T 26.63 P 2.23 B 13.09]
t=5166 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.62 P 2.22 B 13.09]
t=5167 A0 observe() -> ok [T 26.62 P 2.22 B 13.09]
t=5167 A1 observe() -> ok [T 26.62 P 2.22 B 13.09]
t=5167 A1 advance_ticks(ticks=160) -> success [T 26.02 P 1.24 B 12.81]
t=5327 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.02 P 1.23 B 12.81]
t=5328 A0 observe() -> ok [T 26.02 P 1.23 B 12.81]
t=5328 A1 observe() -> ok [T 26.02 P 1.23 B 12.81]
t=5328 A1 advance_ticks(ticks=30) -> success [T 25.91 P 1.05 B 12.76]
t=5358 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 27.90 P 1.04 B 12.76]
t=5359 A0 observe() -> ok [T 27.90 P 1.04 B 12.76]
t=5359 A1 observe() -> ok [T 27.90 P 1.04 B 12.76]
t=5359 A0 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 27.90 P 1.04 B 12.76]
t=5360 A1 observe() -> ok [T 27.90 P 1.04 B 12.76]
t=5360 A1 move_to(target_zone=1) -> pending STALE(ended,age=None) [T 27.90 P 1.03 B 12.75]
t=5361 A0 advance_ticks(ticks=160) -> success [T 27.30 P 0.05 B 12.48]
t=5521 A0 observe() -> ok [T 27.30 P 0.05 B 12.48]
t=5521 A1 observe() -> ok [T 27.30 P 0.05 B 12.48]
t=5521 A0 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 27.29 P 0.04 B 12.48]
t=5522 A0 advance_ticks(ticks=15) -> success [T 27.24 P 0.00 B 12.45]
t=5537 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 27.23 P 0.00 B 12.45]
t=5538 A1 observe() -> ok [T 27.23 P 0.00 B 12.45]
t=5538 A0 advance_ticks(ticks=100) -> pending [T 26.86 P 0.00 B 12.28]
t=5638 A1 observe() -> ok [T 26.86 P 0.00 B 12.28]
t=5638 A1 gather(resource_type=GeothermalOre) -> started STALE(arrival_bet,age=None) [T 26.85 P 0.00 B 12.27]
t=5639 A0 observe() -> ok [T 26.85 P 0.00 B 12.27]
t=5639 A1 advance_ticks(ticks=15) -> success [T 26.80 P 0.00 B 12.25]
t=5654 A0 observe() -> ok [T 26.80 P 0.00 B 12.25]
t=5654 A1 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 26.79 P 0.00 B 12.25]
t=5655 A0 observe() -> ok [T 26.79 P 0.00 B 12.25]
t=5655 A0 advance_ticks(ticks=90) -> success [T 26.46 P 0.00 B 12.09]
t=5745 A0 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 26.45 P 0.00 B 12.09]
t=5746 A0 advance_ticks(ticks=60) -> pending [T 26.23 P 0.00 B 11.99]
t=5806 A0 advance_ticks(ticks=30) -> pending [T 26.12 P 0.00 B 11.94]
t=5836 A0 advance_ticks(ticks=15) -> pending [T 26.06 P 0.00 B 11.91]
t=5851 A0 advance_ticks(ticks=8) -> pending [T 26.03 P 0.00 B 11.90]
t=5859 A0 advance_ticks(ticks=4) -> pending [T 26.01 P 0.00 B 11.89]
t=5863 A0 advance_ticks(ticks=2) -> success [T 26.01 P 0.00 B 11.89]
t=5865 A0 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 28.00 P 0.00 B 11.88]
t=5866 A0 observe() -> ok [T 28.00 P 0.00 B 11.88]
t=5866 A1 observe() -> ok [T 28.00 P 0.00 B 11.88]
t=5866 A0 observe() -> ok [T 28.00 P 0.00 B 11.88]
t=5866 A1 wait_for(max_ticks=100) -> success [T 27.79 P 0.00 B 11.78]
t=5924 A1 process(input_slot=0,station=0) -> started STALE(arrival_bet,age=None) [T 27.78 P 0.00 B 11.78]
t=5925 A1 wait_for(max_ticks=100) -> pending [T 27.41 P 0.00 B 11.61]
t=6025 A1 advance_ticks(ticks=10) -> pending [T 27.37 P 0.00 B 11.59]
t=6035 A1 advance_ticks(ticks=5) -> pending [T 27.35 P 0.00 B 11.58]
t=6040 A1 wait_for(max_ticks=20) -> success [T 27.34 P 0.00 B 11.58]
t=6043 A1 deposit(target=0,slot=1) -> success STALE(ended,age=None) [T 30.34 P 0.00 B 11.58]
t=6044 A0 observe() -> ok [T 30.34 P 0.00 B 11.58]
t=6044 A0 move_to(target_zone=3) -> pending STALE(ended,age=None) [T 30.33 P 0.00 B 11.57]
t=6045 A1 observe() -> ok [T 30.33 P 0.00 B 11.57]
t=6045 A1 move_to(target_zone=2) -> pending STALE(ended,age=None) [T 30.33 P 0.00 B 11.57]
t=6046 A1 move_to(target_zone=3) -> pending [T 30.32 P 0.00 B 11.57]
t=6047 A0 advance_ticks(ticks=100) -> pending [T 29.95 P 0.00 B 11.40]
t=6147 A1 advance_ticks(ticks=100) -> pending [T 29.57 P 0.00 B 11.23]
t=6247 A0 advance_ticks(ticks=100) -> success [T 29.20 P 0.00 B 11.05]
t=6347 A0 observe() -> ok [T 29.20 P 0.00 B 11.05]
t=6347 A0 gather(resource_type=CryoCrystal) -> started STALE(arrival_bet,age=None) [T 29.20 P 0.00 B 11.05]
t=6348 A1 observe() -> ok [T 29.20 P 0.00 B 11.05]
t=6348 A0 advance_ticks(ticks=15) -> success [T 29.14 P 0.00 B 11.03]
t=6363 A1 observe() -> ok [T 29.14 P 0.00 B 11.03]
t=6363 A0 move_to(target_zone=0) -> pending STALE(ended,age=None) [T 29.14 P 0.00 B 11.02]
t=6364 A1 observe() -> ok [T 29.14 P 0.00 B 11.02]
t=6364 A0 advance_ticks(ticks=10) -> pending [T 29.10 P 0.00 B 11.01]
t=6374 A1 observe() -> ok [T 29.10 P 0.00 B 11.01]
t=6374 A0 advance_ticks(ticks=100) -> pending [T 28.72 P 0.00 B 10.83]
t=6474 A0 observe() -> ok [T 28.72 P 0.00 B 10.83]
t=6474 A1 observe() -> ok [T 28.72 P 0.00 B 10.83]
t=6474 A0 observe() -> ok [T 28.72 P 0.00 B 10.83]
t=6474 A0 advance_ticks(ticks=100) -> finished [T 28.50 P 0.00 B 10.73]
