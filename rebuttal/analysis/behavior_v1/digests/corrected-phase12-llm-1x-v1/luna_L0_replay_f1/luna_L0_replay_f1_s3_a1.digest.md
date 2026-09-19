## H. HEADER
t=0-5554 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s3_a1 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=3
t=0-5554 outcome=loss survival=5554/18000 realized_gap=103.64 cv=0.92 turns: decision=302 dispatch=54 dispatch_all=54 observe=248 clock=0 get_rules=0 no_tool=1 fail=0
t=0-5554 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=4.304 censored=None infra_excluded=False
t=0-5554 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-5554 digest_version=1.1 est_tokens=9065 compressed=none warnings=0

## M. BUFFER MILESTONES
t=14 0% T=19.9/100 P=24.9/100 B=20.0/100 I=100.0
t=1770 10% T=18.4/100 P=17.1/100 B=16.9/100 I=100.0
t=3596 20% T=11.5/100 P=5.9/100 B=17.8/100 I=100.0
t=5394 30% T=13.8/100 P=0.0/100(OFF) B=16.7/100 I=15.9
t=14 thermal first < 25% of max (19.95/100)
t=14 power first < 25% of max (24.91/100)
t=3097 power first < 10% of max (8.95/100)
t=14 biofilter first < 25% of max (19.98/100)
t=4557-5554 power OFFLINE until death/horizon | at onset: 
t=4557 integrity first < 100 (99.60)
t=5554 integrity floor 0.00
t=5554 DEATH killing lane(s): power

## T. TRIP/CYCLE TABLE
t=22-983 A0.C1 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.9->19.8] | idle 631t in 4 spans (long: t=356-692) | turns: 5 dispatch, 17 observe, 0 clock, 0 fail
t=984-1982 A0.C2 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.8->18.8] | idle 680t in 5 spans (long: t=1380-1716) | turns: 5 dispatch, 12 observe, 0 clock, 0 fail
t=1983-3773 A0.C3 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 15.9->17.9] | idle 1472t in 5 spans (long: t=2448-3096,t=3097-3450) | turns: 5 dispatch, 13 observe, 0 clock, 0 fail
t=3774-4521 A0.C4 Z0>Z1 ?t | gather x1 XenofloraSample xeno | >Z0 ?t | process x1 | deposit x1 biofilter [B 16.4->18.3] | idle 380t in 2 spans (long: t=4092-4389) | turns: 5 dispatch, 34 observe, 0 clock, 0 fail
t=4522-5408 A0.C5 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 11.2->14.2] | idle 507t in 3 spans (long: t=4839-5153) | turns: 5 dispatch, 43 observe, 0 clock, 0 fail
t=5409-5554 A0.C6 Z0>Z3 ?t | ABORTED no gather | turns: 1 dispatch, 4 observe, 0 clock, 0 fail
t=0-5554 A0 SUMMARY cycles=6 slots/trip={0: 1, 1: 5} lane_mix={'thermal': 2, 'biofilter': 3} mean_cycle=921t idle=3670t (66.1% of survival; threshold 25t of loop 500t) turns={'observe': 124, 'move_to': 11, 'gather': 5, 'process': 5, 'deposit': 5}
t=33-1110 A1.C1 Z0>Z3 ?t | gather x1 CryoCrystal cryo | >Z0 ?t | process x1 | deposit x1 power [P 19.6->22.4] | idle 838t in 5 spans (long: t=404-762) | turns: 5 dispatch, 14 observe, 0 clock, 0 fail
t=1111-2043 A1.C2 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 16.4->18.4] | idle 723t in 5 spans (long: t=1770-2043) | turns: 5 dispatch, 12 observe, 0 clock, 0 fail
t=2044-3855 A1.C3 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 11.0->13.0] | idle 1585t in 4 spans (long: t=2204-2835,t=2851-3509) | turns: 5 dispatch, 16 observe, 0 clock, 0 fail
t=3856-4457 A1.C4 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 10.8->12.7] | idle 374t in 4 spans | turns: 5 dispatch, 29 observe, 0 clock, 0 fail
t=4458-5189 A1.C5 Z0>Z2 ?t | gather x1 GeothermalOre ore | >Z0 ?t | process x1 | deposit x1 thermal [T 10.2->12.1] | idle 480t in 4 spans | turns: 5 dispatch, 35 observe, 0 clock, 0 fail
t=5190-5554 A1.C6 Z0>Z1 ?t | gather x1 GeothermalOre ore | >Z0 ?t | idle 30t in 1 spans | turns: 3 dispatch, 18 observe, 0 clock, 0 fail
t=0-5554 A1 SUMMARY cycles=6 slots/trip={1: 6} lane_mix={'power': 1, 'thermal': 5} mean_cycle=919t idle=4030t (72.6% of survival; threshold 25t of loop 500t) turns={'move_to': 12, 'observe': 124, 'gather': 6, 'process': 5, 'deposit': 5}

## E. EVENT LOG
t=0 E.1 STALE-basis dispatches: 52/54 dispatch turns (basis action already ended: 31; arrival bets while basis showed en route: 21; failed among stale: 0; basis age p50=None max=None ticks). Per-dispatch flags are in the step list.
t=32 E.2 conversation_reset (not tied to a compaction row)
t=54 E.3 conversation_reset (not tied to a compaction row)
t=113 E.4 conversation_reset (not tied to a compaction row)
t=132 E.5 conversation_reset (not tied to a compaction row)
t=178 E.6 conversation_reset (not tied to a compaction row)
t=196 E.7 conversation_reset (not tied to a compaction row)
t=224 E.8 conversation_reset (not tied to a compaction row)
t=290 E.9 conversation_reset (not tied to a compaction row)
t=331 E.10 conversation_reset (not tied to a compaction row)
t=363 E.11 conversation_reset (not tied to a compaction row)
t=387 E.12 conversation_reset (not tied to a compaction row)
t=437 E.13 conversation_reset (not tied to a compaction row)
t=483 E.14 conversation_reset (not tied to a compaction row)
t=525 E.15 conversation_reset (not tied to a compaction row)
t=562 E.16 conversation_reset (not tied to a compaction row)
t=636 E.17 conversation_reset (not tied to a compaction row)
t=715 E.18 conversation_reset (not tied to a compaction row)
t=827 E.19 conversation_reset (not tied to a compaction row)
t=873 E.20 conversation_reset (not tied to a compaction row)
t=950 E.21 conversation_reset (not tied to a compaction row)
t=1041 E.22 conversation_reset (not tied to a compaction row)
t=1076 E.23 conversation_reset (not tied to a compaction row)
t=1122 E.24 conversation_reset (not tied to a compaction row)
t=1223 E.25 conversation_reset (not tied to a compaction row)
t=1250 E.26 conversation_reset (not tied to a compaction row)
t=1282 E.27 conversation_reset (not tied to a compaction row)
t=1342 E.28 conversation_reset (not tied to a compaction row)
t=1371 E.29 conversation_reset (not tied to a compaction row)
t=1425 E.30 conversation_reset (not tied to a compaction row)
t=1487 E.31 conversation_reset (not tied to a compaction row)
t=1540 E.32 conversation_reset (not tied to a compaction row)
t=1607 E.33 conversation_reset (not tied to a compaction row)
t=1676 E.34 conversation_reset (not tied to a compaction row)
t=1716 E.35 conversation_reset (not tied to a compaction row)
t=1769 E.36 conversation_reset (not tied to a compaction row)
t=1853 E.37 conversation_reset (not tied to a compaction row)
t=1971 E.38 conversation_reset (not tied to a compaction row)
t=2019 E.39 conversation_reset (not tied to a compaction row)
t=2088 E.40 conversation_reset (not tied to a compaction row)
t=2196 E.41 conversation_reset (not tied to a compaction row)
t=2365 E.42 conversation_reset (not tied to a compaction row)
t=2565 E.43 conversation_reset (not tied to a compaction row)
t=2708 E.44 conversation_reset (not tied to a compaction row)
t=2866 E.45 conversation_reset (not tied to a compaction row)
t=3096 E.46 request_retries=1 on move_to
t=3349 E.47 request_retries=1 on observe
t=3349 E.48 conversation_reset (not tied to a compaction row)
t=3435 E.49 conversation_reset (not tied to a compaction row)
t=3479 E.50 conversation_reset (not tied to a compaction row)
t=3517 E.51 conversation_reset (not tied to a compaction row)
t=3555 E.52 conversation_reset (not tied to a compaction row)
t=3583 E.53 conversation_reset (not tied to a compaction row)
t=3630 E.54 conversation_reset (not tied to a compaction row)
t=3656 E.55 conversation_reset (not tied to a compaction row)
t=3679 E.56 conversation_reset (not tied to a compaction row)
t=3703 E.57 conversation_reset (not tied to a compaction row)
t=3740 E.58 conversation_reset (not tied to a compaction row)
t=3762 E.59 conversation_reset (not tied to a compaction row)
t=3801 E.60 conversation_reset (not tied to a compaction row)
t=3839 E.61 conversation_reset (not tied to a compaction row)
t=3871 E.62 conversation_reset (not tied to a compaction row)
t=3896 E.63 conversation_reset (not tied to a compaction row)
t=3940 E.64 conversation_reset (not tied to a compaction row)
t=3960 E.65 conversation_reset (not tied to a compaction row)
t=3989 E.66 conversation_reset (not tied to a compaction row)
t=4005 E.67 conversation_reset (not tied to a compaction row)
t=4021 E.68 conversation_reset (not tied to a compaction row)
t=4035 E.69 conversation_reset (not tied to a compaction row)
t=4051 E.70 conversation_reset (not tied to a compaction row)
t=4067 E.71 conversation_reset (not tied to a compaction row)
t=4084 E.72 conversation_reset (not tied to a compaction row)
t=4098 E.73 conversation_reset (not tied to a compaction row)
t=4113 E.74 conversation_reset (not tied to a compaction row)
t=4125 E.75 conversation_reset (not tied to a compaction row)
t=4139 E.76 conversation_reset (not tied to a compaction row)
t=4152 E.77 conversation_reset (not tied to a compaction row)
t=4166 E.78 conversation_reset (not tied to a compaction row)
t=4178 E.79 conversation_reset (not tied to a compaction row)
t=4191 E.80 conversation_reset (not tied to a compaction row)
t=4209 E.81 conversation_reset (not tied to a compaction row)
t=4237 E.82 conversation_reset (not tied to a compaction row)
t=4255 E.83 conversation_reset (not tied to a compaction row)
t=4278 E.84 conversation_reset (not tied to a compaction row)
t=4296 E.85 conversation_reset (not tied to a compaction row)
t=4311 E.86 conversation_reset (not tied to a compaction row)
t=4336 E.87 conversation_reset (not tied to a compaction row)
t=4366 E.88 conversation_reset (not tied to a compaction row)
t=4382 E.89 conversation_reset (not tied to a compaction row)
t=4396 E.90 conversation_reset (not tied to a compaction row)
t=4412 E.91 conversation_reset (not tied to a compaction row)
t=4426 E.92 conversation_reset (not tied to a compaction row)
t=4437 E.93 conversation_reset (not tied to a compaction row)
t=4450 E.94 conversation_reset (not tied to a compaction row)
t=4464 E.95 conversation_reset (not tied to a compaction row)
t=4477 E.96 conversation_reset (not tied to a compaction row)
t=4490 E.97 conversation_reset (not tied to a compaction row)
t=4502 E.98 conversation_reset (not tied to a compaction row)
t=4514 E.99 conversation_reset (not tied to a compaction row)
t=4528 E.100 conversation_reset (not tied to a compaction row)
t=4543 E.101 conversation_reset (not tied to a compaction row)
t=4557-5554 E.102 integrity 100.0->0.0 over 106 steps (declining)
t=4557 E.103 conversation_reset (not tied to a compaction row)
t=4557 E.104 power OFFLINE (buffer 0.00) | agents: 
t=4570 E.105 conversation_reset (not tied to a compaction row)
t=4582 E.106 conversation_reset (not tied to a compaction row)
t=4595 E.107 conversation_reset (not tied to a compaction row)
t=4611 E.108 conversation_reset (not tied to a compaction row)
t=4624 E.109 conversation_reset (not tied to a compaction row)
t=4638 E.110 conversation_reset (not tied to a compaction row)
t=4652 E.111 conversation_reset (not tied to a compaction row)
t=4665 E.112 conversation_reset (not tied to a compaction row)
t=4698 E.113 conversation_reset (not tied to a compaction row)
t=4714 E.114 conversation_reset (not tied to a compaction row)
t=4730 E.115 conversation_reset (not tied to a compaction row)
t=4744 E.116 conversation_reset (not tied to a compaction row)
t=4761 E.117 conversation_reset (not tied to a compaction row)
t=4775 E.118 conversation_reset (not tied to a compaction row)
t=4790 E.119 conversation_reset (not tied to a compaction row)
t=4807 E.120 conversation_reset (not tied to a compaction row)
t=4838 E.121 conversation_reset (not tied to a compaction row)
t=4864 E.122 conversation_reset (not tied to a compaction row)
t=4883 E.123 conversation_reset (not tied to a compaction row)
t=4899 E.124 conversation_reset (not tied to a compaction row)
t=4912 E.125 conversation_reset (not tied to a compaction row)
t=4930 E.126 conversation_reset (not tied to a compaction row)
t=4953 E.127 conversation_reset (not tied to a compaction row)
t=4998 E.128 conversation_reset (not tied to a compaction row)
t=5031 E.129 conversation_reset (not tied to a compaction row)
t=5046 E.130 conversation_reset (not tied to a compaction row)
t=5063 E.131 conversation_reset (not tied to a compaction row)
t=5095 E.132 conversation_reset (not tied to a compaction row)
t=5135 E.133 conversation_reset (not tied to a compaction row)
t=5167 E.134 conversation_reset (not tied to a compaction row)
t=5182 E.135 conversation_reset (not tied to a compaction row)
t=5196 E.136 conversation_reset (not tied to a compaction row)
t=5216 E.137 conversation_reset (not tied to a compaction row)
t=5240 E.138 conversation_reset (not tied to a compaction row)
t=5257 E.139 conversation_reset (not tied to a compaction row)
t=5273 E.140 conversation_reset (not tied to a compaction row)
t=5289 E.141 conversation_reset (not tied to a compaction row)
t=5304 E.142 conversation_reset (not tied to a compaction row)
t=5319 E.143 conversation_reset (not tied to a compaction row)
t=5333 E.144 conversation_reset (not tied to a compaction row)
t=5347 E.145 conversation_reset (not tied to a compaction row)
t=5362 E.146 conversation_reset (not tied to a compaction row)
t=5376 E.147 conversation_reset (not tied to a compaction row)
t=5387 E.148 conversation_reset (not tied to a compaction row)
t=5401 E.149 conversation_reset (not tied to a compaction row)
t=5419 E.150 conversation_reset (not tied to a compaction row)
t=5446 E.151 conversation_reset (not tied to a compaction row)
t=5461 E.152 conversation_reset (not tied to a compaction row)
t=5478 E.153 conversation_reset (not tied to a compaction row)
t=5514 E.154 conversation_reset (not tied to a compaction row)
t=5528 E.155 conversation_reset (not tied to a compaction row)
t=5541 E.156 no_tool_call x1 (model replied without a tool call; first step 301)
t=5548 E.157 conversation_reset (not tied to a compaction row)
t=5556 E.158 terminal_state -> terminal_loss
t=5394-5554 TERMINAL SEGMENT (last 15 decision turns):
t=5394 A1 observe() -> ok +7t [T 13.77 P 0.00 B 16.70]
t=5401 A0 observe() -> ok +7t [T 13.75 P 0.00 B 16.69]
t=5408 A0 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 13.72 P 0.00 B 16.67]
t=5419 A1 observe() -> ok +10t [T 13.68 P 0.00 B 16.66]
t=5430 A0 observe() -> ok +11t [T 13.64 P 0.00 B 16.64]
t=5446 A1 observe() -> ok +16t [T 13.58 P 0.00 B 16.61]
t=5454 A1 observe() -> ok +8t [T 13.55 P 0.00 B 16.60]
t=5461 A1 observe() -> ok +7t [T 13.52 P 0.00 B 16.58]
t=5468 A1 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 13.49 P 0.00 B 16.57]
t=5478 A0 observe() -> ok +9t [T 13.46 P 0.00 B 16.55]
t=5494 A1 observe() -> ok +16t [T 13.40 P 0.00 B 16.53]
t=5514 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=None) [T 13.32 P 0.00 B 16.49]
t=5521 A0 observe() -> ok +6t [T 13.30 P 0.00 B 16.48]
t=5528 A1 observe() -> ok +7t [T 13.27 P 0.00 B 16.47]
t=5548 A0 observe() -> ok +7t [T 13.20 P 0.00 B 16.43]
t=4800-5554 LAST DISPATCHES (last 10 dispatch turns incl. failed, may overlap the segment above):
t=4800 A0 gather(resource_type=GeothermalOre) -> started +10t STALE(arrival_bet,age=None) [T 11.00 P 0.00 B 17.72]
t=4838 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=None) [T 10.85 P 0.00 B 17.66]
t=4864 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=None) [T 10.76 P 0.00 B 17.61]
t=5031 A1 deposit(target=0,slot=1) -> success +26t STALE(ended,age=None) [T 12.13 P 0.00 B 17.32]
t=5153 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=None) [T 11.67 P 0.00 B 17.11]
t=5189 A1 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 11.54 P 0.00 B 17.05]
t=5280 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 14.20 P 0.00 B 16.89]
t=5408 A0 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 13.72 P 0.00 B 16.67]
t=5468 A1 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 13.49 P 0.00 B 16.57]
t=5514 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=None) [T 13.32 P 0.00 B 16.49]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=19 observe=52 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:9 A1:10
t=1800-3600 dispatch=9 observe=22 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:6 A1:3
t=3600-5400 dispatch=23 observe=163 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:10 A1:13
t=5400-7200 dispatch=3 observe=11 wait_for=0 advance_ticks=0 get_rules=0 no_tool=1 fail=0 | dispatch balance A0:1 A1:2
t=4113-4278 longest consecutive observe run: 21 turns, 165 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=14 A0 observe() -> ok +13t [T 19.95 P 24.91 B 19.98]
t=21 A0 move_to(target_zone=1) -> pending +7t [T 19.92 P 24.86 B 19.96]
t=32 A1 move_to(target_zone=3) -> pending +10t [T 19.88 P 24.80 B 19.94]
t=43 A0 observe() -> ok +10t [T 19.84 P 24.74 B 19.93]
t=54 A1 observe() -> ok +11t [T 19.80 P 24.67 B 19.91]
t=75 A0 observe() -> ok +21t [T 19.72 P 24.54 B 19.87]
t=113 A1 observe() -> ok +38t [T 19.58 P 24.31 B 19.81]
t=124 A0 observe() -> ok +11t [T 19.54 P 24.24 B 19.79]
t=132 A1 observe() -> ok +8t [T 19.51 P 24.19 B 19.77]
t=156 A0 observe() -> ok +24t [T 19.42 P 24.04 B 19.73]
t=178 A1 observe() -> ok +22t [T 19.33 P 23.91 B 19.69]
t=185 A0 observe() -> ok +7t [T 19.31 P 23.86 B 19.68]
t=196 A1 observe() -> ok +11t [T 19.27 P 23.79 B 19.66]
t=214 A0 observe() -> ok +18t [T 19.20 P 23.68 B 19.63]
t=224 A1 observe() -> ok +10t [T 19.16 P 23.62 B 19.61]
t=253 A1 gather(resource_type=CryoCrystal) -> started +29t STALE(arrival_bet,age=None) [T 19.05 P 23.44 B 19.56]
t=290 A0 observe() -> ok +36t [T 18.91 P 23.22 B 19.50]
t=303 A0 gather(resource_type=GeothermalOre) -> started +13t STALE(arrival_bet,age=None) [T 18.86 P 23.13 B 19.48]
t=331 A0 observe() -> ok +27t [T 18.76 P 22.96 B 19.43]
t=355 A0 move_to(target_zone=0) -> pending +24t STALE(ended,age=None) [T 18.67 P 22.81 B 19.39]
t=363 A0 observe() -> ok +7t [T 18.64 P 22.77 B 19.37]
t=373 A1 observe() -> ok +10t [T 18.60 P 22.71 B 19.36]
t=387 A0 observe() -> ok +14t [T 18.55 P 22.62 B 19.33]
t=403 A1 move_to(target_zone=0) -> pending +16t STALE(ended,age=None) [T 18.49 P 22.52 B 19.30]
t=437 A0 observe() -> ok +33t [T 18.36 P 22.31 B 19.25]
t=464 A1 observe() -> ok +27t [T 18.26 P 22.15 B 19.20]
t=483 A0 observe() -> ok +19t [T 18.19 P 22.03 B 19.17]
t=509 A1 observe() -> ok +26t [T 18.09 P 21.87 B 19.12]
t=525 A0 observe() -> ok +16t [T 18.03 P 21.77 B 19.09]
t=548 A1 observe() -> ok +23t [T 17.95 P 21.63 B 19.06]
t=562 A1 observe() -> ok +14t [T 17.89 P 21.54 B 19.03]
t=603 A0 observe() -> ok +41t [T 17.74 P 21.29 B 18.96]
t=636 A0 observe() -> ok +33t [T 17.62 P 21.09 B 18.90]
t=692 A0 process(input_slot=0,station=0) -> started +56t STALE(arrival_bet,age=None) [T 17.40 P 20.74 B 18.81]
t=715 A1 observe() -> ok +22t [T 17.32 P 20.60 B 18.77]
t=762 A1 process(input_slot=0,station=0) -> started +47t STALE(arrival_bet,age=None) [T 17.14 P 20.31 B 18.68]
t=827 A0 observe() -> ok +64t [T 16.90 P 19.91 B 18.57]
t=846 A0 deposit(target=0,slot=1) -> success +19t STALE(ended,age=None) [T 19.82 P 19.79 B 18.54]
t=873 A1 observe() -> ok +26t [T 19.73 P 19.63 B 18.49]
t=913 A1 deposit(target=0,slot=1) -> success +40t STALE(ended,age=None) [T 19.57 P 22.38 B 18.42]
t=950 A0 observe() -> ok +36t [T 19.44 P 22.16 B 18.36]
t=983 A0 move_to(target_zone=1) -> pending +33t STALE(ended,age=None) [T 19.31 P 21.95 B 18.30]
t=1041 A0 observe() -> ok +57t [T 19.10 P 21.60 B 18.21]
t=1052 A1 observe() -> ok +11t [T 19.06 P 21.53 B 18.19]
t=1076 A0 observe() -> ok +24t [T 18.97 P 21.38 B 18.14]
t=1110 A1 move_to(target_zone=2) -> pending +34t STALE(ended,age=None) [T 18.83 P 21.17 B 18.08]
t=1122 A1 observe() -> ok +11t [T 18.79 P 21.10 B 18.07]
t=1137 A1 observe() -> ok +15t [T 18.74 P 21.01 B 18.04]
t=1223 A0 observe() -> ok +86t [T 18.41 P 20.48 B 17.89]
t=1231 A1 observe() -> ok +8t [T 18.38 P 20.43 B 17.88]
t=1250 A0 observe() -> ok +19t [T 18.31 P 20.31 B 17.84]
t=1264 A1 observe() -> ok +14t [T 18.26 P 20.23 B 17.82]
t=1282 A0 observe() -> ok +18t [T 18.19 P 20.12 B 17.79]
t=1309 A0 gather(resource_type=XenofloraSample) -> started +27t STALE(arrival_bet,age=None) [T 18.09 P 19.94 B 17.74]
t=1342 A1 observe() -> ok +32t [T 17.97 P 19.75 B 17.69]
t=1352 A1 gather(resource_type=GeothermalOre) -> started +10t STALE(arrival_bet,age=None) [T 17.93 P 19.68 B 17.67]
t=1371 A0 observe() -> ok +18t [T 17.86 P 19.57 B 17.64]
t=1379 A0 move_to(target_zone=0) -> pending +8t STALE(ended,age=None) [T 17.83 P 19.51 B 17.62]
t=1425 A1 observe() -> ok +45t [T 17.66 P 19.24 B 17.54]
t=1439 A1 move_to(target_zone=0) -> pending +14t STALE(ended,age=None) [T 17.60 P 19.15 B 17.52]
t=1487 A0 observe() -> ok +47t [T 17.42 P 18.86 B 17.44]
t=1497 A1 observe() -> ok +10t [T 17.39 P 18.79 B 17.42]
t=1540 A0 observe() -> ok +43t [T 17.23 P 18.53 B 17.34]
t=1585 A1 observe() -> ok +45t [T 17.06 P 18.25 B 17.27]
t=1607 A0 observe() -> ok +22t [T 16.97 P 18.12 B 17.23]
t=1632 A1 observe() -> ok +25t [T 16.88 P 17.96 B 17.19]
t=1676 A1 process(input_slot=0,station=0) -> started +44t STALE(arrival_bet,age=None) [T 16.71 P 17.69 B 17.11]
t=1707 A0 observe() -> ok +30t [T 16.60 P 17.50 B 17.06]
t=1716 A0 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=None) [T 16.56 P 17.44 B 17.04]
t=1747 A1 observe() -> ok +30t [T 16.45 P 17.26 B 16.99]
t=1769 A1 deposit(target=0,slot=1) -> success +22t STALE(ended,age=None) [T 18.36 P 17.12 B 16.95]
t=1832 A0 observe() -> ok +62t [T 18.13 P 16.73 B 16.84]
t=1853 A0 deposit(target=0,slot=1) -> success +21t STALE(ended,age=None) [T 18.05 P 16.60 B 18.80]
t=1914 A1 observe() -> ok +60t [T 17.82 P 16.23 B 18.70]
t=1971 A0 observe() -> ok +57t [T 17.61 P 15.88 B 18.60]
t=1982 A0 move_to(target_zone=1) -> pending +11t STALE(ended,age=None) [T 17.56 P 15.81 B 18.58]
t=2019 A1 observe() -> ok +36t [T 17.43 P 15.58 B 18.52]
t=2043 A1 move_to(target_zone=2) -> pending +24t STALE(ended,age=None) [T 17.34 P 15.43 B 18.48]
t=2088 A0 observe() -> ok +44t [T 17.17 P 15.16 B 18.40]
t=2141 A1 observe() -> ok +53t [T 16.97 P 14.83 B 18.31]
t=2196 A0 observe() -> ok +55t [T 16.77 P 14.50 B 18.21]
t=2316 A1 observe() -> ok +120t [T 16.32 P 13.76 B 18.01]
t=2365 A0 observe() -> ok +49t [T 16.13 P 13.46 B 17.92]
t=2432 A0 gather(resource_type=XenofloraSample) -> started +67t STALE(arrival_bet,age=None) [T 15.88 P 13.04 B 17.80]
t=2565 A1 observe() -> ok +132t [T 15.38 P 12.23 B 17.58]
t=2621 A0 observe() -> ok +56t [T 15.17 P 11.88 B 17.48]
t=2708 A1 observe() -> ok +87t [T 14.85 P 11.35 B 17.33]
t=2835 A1 gather(resource_type=GeothermalOre) -> started +127t STALE(arrival_bet,age=None) [T 14.37 P 10.56 B 17.11]
t=2866 A0 observe() -> ok +30t [T 14.25 P 10.38 B 17.06]
t=3096 A0 move_to(target_zone=0) -> pending +230t STALE(ended,age=None) [T 13.39 P 8.95 B 16.66]
t=3349 A0 observe() -> ok +252t [T 12.44 P 7.40 B 16.23]
t=3418 A1 observe() -> ok +69t [T 12.18 P 6.98 B 16.11]
t=3435 A0 observe() -> ok +17t [T 12.12 P 6.88 B 16.08]
t=3450 A0 process(input_slot=0,station=0) -> started +15t STALE(arrival_bet,age=None) [T 12.06 P 6.78 B 16.05]
t=3479 A1 observe() -> ok +28t [T 11.95 P 6.61 B 16.00]
t=3509 A1 move_to(target_zone=0) -> pending +30t STALE(ended,age=None) [T 11.84 P 6.41 B 15.95]
t=3517 A0 observe() -> ok +7t [T 11.81 P 6.37 B 15.94]
t=3524 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 11.78 P 6.32 B 17.92]
t=3555 A1 observe() -> ok +30t [T 11.67 P 6.14 B 17.87]
t=3564 A0 observe() -> ok +9t [T 11.64 P 6.08 B 17.85]
t=3583 A1 observe() -> ok +19t [T 11.56 P 5.97 B 17.82]
t=3596 A1 observe() -> ok +13t [T 11.52 P 5.89 B 17.80]
t=3630 A0 observe() -> ok +34t [T 11.39 P 5.68 B 17.74]
t=3638 A1 observe() -> ok +8t [T 11.36 P 5.63 B 17.73]
t=3656 A0 observe() -> ok +18t [T 11.29 P 5.52 B 17.70]
t=3668 A1 observe() -> ok +12t [T 11.25 P 5.44 B 17.68]
t=3679 A1 observe() -> ok +11t [T 11.20 P 5.38 B 17.66]
t=3692 A1 process(input_slot=0,station=0) -> started +13t STALE(arrival_bet,age=None) [T 11.15 P 5.29 B 17.63]
t=3703 A0 observe() -> ok +10t [T 11.11 P 5.23 B 17.62]
t=3730 A1 observe() -> ok +27t [T 11.01 P 5.06 B 17.57]
t=3740 A1 deposit(target=0,slot=1) -> success +10t STALE(ended,age=None) [T 12.97 P 4.99 B 17.55]
t=3754 A0 observe() -> ok +13t [T 12.92 P 4.91 B 17.53]
t=3762 A1 observe() -> ok +8t [T 12.89 P 4.86 B 17.51]
t=3773 A0 move_to(target_zone=1) -> pending +11t STALE(ended,age=None) [T 12.85 P 4.79 B 17.49]
t=3801 A1 observe() -> ok +27t [T 12.75 P 4.63 B 17.45]
t=3809 A0 observe() -> ok +8t [T 12.72 P 4.58 B 17.43]
t=3839 A1 observe() -> ok +30t [T 12.60 P 4.39 B 17.38]
t=3855 A1 move_to(target_zone=2) -> pending +16t STALE(ended,age=None) [T 12.54 P 4.29 B 17.35]
t=3871 A0 observe() -> ok +15t [T 12.48 P 4.19 B 17.33]
t=3879 A1 observe() -> ok +8t [T 12.45 P 4.15 B 17.31]
t=3896 A0 observe() -> ok +17t [T 12.39 P 4.04 B 17.28]
t=3921 A1 observe() -> ok +25t [T 12.30 P 3.89 B 17.24]
t=3940 A0 observe() -> ok +19t [T 12.23 P 3.77 B 17.21]
t=3953 A1 observe() -> ok +13t [T 12.18 P 3.69 B 17.18]
t=3960 A0 observe() -> ok +7t [T 12.15 P 3.65 B 17.17]
t=3978 A1 observe() -> ok +18t [T 12.08 P 3.54 B 17.14]
t=3989 A0 observe() -> ok +11t [T 12.04 P 3.47 B 17.12]
t=3995 A1 observe() -> ok +6t [T 12.02 P 3.43 B 17.11]
t=4005 A0 observe() -> ok +10t [T 11.98 P 3.37 B 17.09]
t=4013 A1 observe() -> ok +8t [T 11.95 P 3.32 B 17.08]
t=4021 A0 observe() -> ok +8t [T 11.92 P 3.27 B 17.07]
t=4027 A1 observe() -> ok +6t [T 11.90 P 3.24 B 17.06]
t=4035 A0 observe() -> ok +8t [T 11.87 P 3.19 B 17.04]
t=4042 A1 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 11.84 P 3.14 B 17.03]
t=4051 A0 observe() -> ok +8t [T 11.81 P 3.09 B 17.02]
t=4058 A0 gather(resource_type=XenofloraSample) -> started +7t STALE(arrival_bet,age=None) [T 11.78 P 3.04 B 17.00]
t=4067 A1 observe() -> ok +8t [T 11.75 P 2.99 B 16.99]
t=4076 A0 observe() -> ok +9t [T 11.72 P 2.93 B 16.97]
t=4084 A1 observe() -> ok +8t [T 11.69 P 2.88 B 16.96]
t=4091 A0 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 11.66 P 2.84 B 16.94]
t=4098 A1 observe() -> ok +6t [T 11.63 P 2.80 B 16.93]
t=4105 A1 move_to(target_zone=0) -> pending +7t STALE(ended,age=None) [T 11.60 P 2.75 B 16.92]
t=4113 A1 observe() -> ok +7t [T 11.58 P 2.71 B 16.91]
t=4119 A0 observe() -> ok +6t [T 11.55 P 2.67 B 16.90]
t=4125 A1 observe() -> ok +6t [T 11.53 P 2.63 B 16.89]
t=4132 A0 observe() -> ok +7t [T 11.51 P 2.59 B 16.88]
t=4139 A1 observe() -> ok +7t [T 11.48 P 2.55 B 16.86]
t=4145 A0 observe() -> ok +6t [T 11.46 P 2.51 B 16.85]
t=4152 A1 observe() -> ok +7t [T 11.43 P 2.47 B 16.84]
t=4158 A0 observe() -> ok +6t [T 11.41 P 2.43 B 16.83]
t=4166 A1 observe() -> ok +8t [T 11.38 P 2.38 B 16.82]
t=4171 A0 observe() -> ok +5t [T 11.36 P 2.35 B 16.81]
t=4178 A1 observe() -> ok +7t [T 11.33 P 2.31 B 16.80]
t=4184 A0 observe() -> ok +6t [T 11.31 P 2.27 B 16.79]
t=4191 A1 observe() -> ok +7t [T 11.28 P 2.23 B 16.77]
t=4197 A0 observe() -> ok +6t [T 11.26 P 2.19 B 16.76]
t=4209 A1 observe() -> ok +12t [T 11.22 P 2.12 B 16.74]
t=4221 A0 observe() -> ok +12t [T 11.17 P 2.04 B 16.72]
t=4237 A1 observe() -> ok +16t [T 11.11 P 1.94 B 16.69]
t=4247 A0 observe() -> ok +10t [T 11.07 P 1.88 B 16.68]
t=4255 A1 observe() -> ok +8t [T 11.04 P 1.83 B 16.66]
t=4268 A0 observe() -> ok +13t [T 11.00 P 1.75 B 16.64]
t=4278 A1 observe() -> ok +10t [T 10.96 P 1.69 B 16.62]
t=4287 A1 process(input_slot=0,station=0) -> started +9t STALE(arrival_bet,age=None) [T 10.92 P 1.63 B 16.61]
t=4296 A0 observe() -> ok +8t [T 10.89 P 1.58 B 16.59]
t=4303 A1 observe() -> ok +7t [T 10.86 P 1.54 B 16.58]
t=4311 A0 observe() -> ok +8t [T 10.83 P 1.49 B 16.57]
t=4320 A1 observe() -> ok +9t [T 10.80 P 1.43 B 16.55]
t=4336 A1 deposit(target=0,slot=1) -> success +16t STALE(ended,age=None) [T 12.74 P 1.33 B 16.52]
t=4348 A0 observe() -> ok +11t [T 12.70 P 1.26 B 16.50]
t=4366 A1 observe() -> ok +18t [T 12.63 P 1.15 B 16.47]
t=4375 A0 observe() -> ok +9t [T 12.59 P 1.09 B 16.46]
t=4382 A1 observe() -> ok +7t [T 12.57 P 1.05 B 16.44]
t=4389 A0 process(input_slot=0,station=0) -> started +7t STALE(arrival_bet,age=None) [T 12.54 P 1.00 B 16.43]
t=4396 A1 observe() -> ok +6t [T 12.52 P 0.97 B 16.42]
t=4405 A0 observe() -> ok +9t [T 12.48 P 0.91 B 16.40]
t=4412 A1 observe() -> ok +7t [T 12.46 P 0.87 B 16.39]
t=4418 A0 observe() -> ok +6t [T 12.43 P 0.83 B 16.38]
t=4426 A1 observe() -> ok +8t [T 12.40 P 0.78 B 16.37]
t=4432 A0 observe() -> ok +6t [T 12.38 P 0.74 B 16.36]
t=4437 A0 deposit(target=0,slot=1) -> success +5t STALE(ended,age=None) [T 12.36 P 0.71 B 18.35]
t=4444 A1 observe() -> ok +6t [T 12.34 P 0.67 B 18.34]
t=4450 A0 observe() -> ok +6t [T 12.31 P 0.63 B 18.33]
t=4457 A1 move_to(target_zone=2) -> pending +7t STALE(ended,age=None) [T 12.28 P 0.58 B 18.31]
t=4464 A0 observe() -> ok +6t [T 12.26 P 0.55 B 18.30]
t=4471 A1 observe() -> ok +7t [T 12.23 P 0.50 B 18.29]
t=4477 A0 observe() -> ok +6t [T 12.21 P 0.47 B 18.28]
t=4483 A1 observe() -> ok +6t [T 12.19 P 0.43 B 18.27]
t=4490 A0 observe() -> ok +7t [T 12.16 P 0.39 B 18.26]
t=4496 A1 observe() -> ok +6t [T 12.14 P 0.35 B 18.25]
t=4502 A0 observe() -> ok +6t [T 12.12 P 0.31 B 18.24]
t=4508 A1 observe() -> ok +6t [T 12.10 P 0.28 B 18.23]
t=4514 A0 observe() -> ok +6t [T 12.07 P 0.24 B 18.22]
t=4521 A0 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 12.04 P 0.19 B 18.20]
t=4528 A1 observe() -> ok +6t [T 12.02 P 0.15 B 18.19]
t=4536 A1 observe() -> ok +8t [T 11.99 P 0.10 B 18.18]
t=4543 A0 observe() -> ok +7t [T 11.96 P 0.06 B 18.17]
t=4551 A1 observe() -> ok +8t [T 11.93 P 0.01 B 18.15]
t=4557 A0 observe() -> ok +6t [T 11.91 P 0.00 B 18.14]
t=4564 A1 observe() -> ok +7t [T 11.89 P 0.00 B 18.13]
t=4570 A1 observe() -> ok +6t [T 11.86 P 0.00 B 18.12]
t=4576 A1 observe() -> ok +6t [T 11.84 P 0.00 B 18.11]
t=4582 A0 observe() -> ok +6t [T 11.82 P 0.00 B 18.10]
t=4589 A1 observe() -> ok +7t [T 11.79 P 0.00 B 18.09]
t=4595 A0 observe() -> ok +6t [T 11.77 P 0.00 B 18.08]
t=4604 A1 observe() -> ok +9t [T 11.74 P 0.00 B 18.06]
t=4611 A1 observe() -> ok +7t [T 11.71 P 0.00 B 18.05]
t=4618 A1 observe() -> ok +7t [T 11.68 P 0.00 B 18.04]
t=4624 A1 observe() -> ok +6t [T 11.66 P 0.00 B 18.03]
t=4630 A1 gather(resource_type=GeothermalOre) -> started +6t STALE(arrival_bet,age=None) [T 11.63 P 0.00 B 18.01]
t=4638 A0 observe() -> ok +7t [T 11.61 P 0.00 B 18.00]
t=4645 A1 observe() -> ok +7t [T 11.58 P 0.00 B 17.99]
t=4652 A0 observe() -> ok +7t [T 11.56 P 0.00 B 17.98]
t=4658 A1 observe() -> ok +6t [T 11.53 P 0.00 B 17.97]
t=4665 A0 observe() -> ok +7t [T 11.51 P 0.00 B 17.96]
t=4675 A1 move_to(target_zone=0) -> pending +10t STALE(ended,age=None) [T 11.47 P 0.00 B 17.94]
t=4698 A0 observe() -> ok +22t [T 11.38 P 0.00 B 17.90]
t=4705 A1 observe() -> ok +7t [T 11.36 P 0.00 B 17.89]
t=4714 A0 observe() -> ok +9t [T 11.32 P 0.00 B 17.87]
t=4723 A0 observe() -> ok +9t [T 11.29 P 0.00 B 17.86]
t=4730 A1 observe() -> ok +7t [T 11.26 P 0.00 B 17.84]
t=4737 A0 observe() -> ok +7t [T 11.24 P 0.00 B 17.83]
t=4744 A1 observe() -> ok +7t [T 11.21 P 0.00 B 17.82]
t=4750 A0 observe() -> ok +6t [T 11.19 P 0.00 B 17.81]
t=4761 A1 observe() -> ok +11t [T 11.15 P 0.00 B 17.79]
t=4768 A0 observe() -> ok +7t [T 11.12 P 0.00 B 17.78]
t=4775 A1 observe() -> ok +7t [T 11.09 P 0.00 B 17.77]
t=4781 A0 observe() -> ok +6t [T 11.07 P 0.00 B 17.76]
t=4790 A0 observe() -> ok +9t [T 11.04 P 0.00 B 17.74]
t=4800 A0 gather(resource_type=GeothermalOre) -> started +10t STALE(arrival_bet,age=None) [T 11.00 P 0.00 B 17.72]
t=4807 A1 observe() -> ok +6t [T 10.97 P 0.00 B 17.71]
t=4816 A0 observe() -> ok +9t [T 10.94 P 0.00 B 17.70]
t=4838 A0 move_to(target_zone=0) -> pending +22t STALE(ended,age=None) [T 10.85 P 0.00 B 17.66]
t=4846 A1 observe() -> ok +7t [T 10.83 P 0.00 B 17.64]
t=4864 A1 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=None) [T 10.76 P 0.00 B 17.61]
t=4872 A0 observe() -> ok +7t [T 10.73 P 0.00 B 17.60]
t=4883 A1 observe() -> ok +11t [T 10.69 P 0.00 B 17.58]
t=4893 A0 observe() -> ok +10t [T 10.65 P 0.00 B 17.56]
t=4899 A1 observe() -> ok +6t [T 10.63 P 0.00 B 17.55]
t=4906 A0 observe() -> ok +7t [T 10.60 P 0.00 B 17.54]
t=4912 A1 observe() -> ok +6t [T 10.58 P 0.00 B 17.53]
t=4921 A0 observe() -> ok +9t [T 10.55 P 0.00 B 17.51]
t=4930 A1 observe() -> ok +9t [T 10.51 P 0.00 B 17.50]
t=4936 A0 observe() -> ok +6t [T 10.49 P 0.00 B 17.49]
t=4953 A1 observe() -> ok +17t [T 10.43 P 0.00 B 17.46]
t=4979 A1 observe() -> ok +26t [T 10.33 P 0.00 B 17.41]
t=4998 A0 observe() -> ok +19t [T 10.26 P 0.00 B 17.38]
t=5005 A1 observe() -> ok +7t [T 10.23 P 0.00 B 17.37]
t=5031 A1 deposit(target=0,slot=1) -> success +26t STALE(ended,age=None) [T 12.13 P 0.00 B 17.32]
t=5039 A0 observe() -> ok +7t [T 12.10 P 0.00 B 17.31]
t=5046 A0 observe() -> ok +7t [T 12.08 P 0.00 B 17.30]
t=5052 A1 observe() -> ok +6t [T 12.06 P 0.00 B 17.29]
t=5063 A0 observe() -> ok +11t [T 12.01 P 0.00 B 17.27]
t=5087 A0 observe() -> ok +24t [T 11.92 P 0.00 B 17.23]
t=5095 A0 observe() -> ok +8t [T 11.89 P 0.00 B 17.21]
t=5112 A1 observe() -> ok +17t [T 11.83 P 0.00 B 17.19]
t=5135 A0 observe() -> ok +23t [T 11.74 P 0.00 B 17.15]
t=5153 A0 process(input_slot=0,station=0) -> started +18t STALE(arrival_bet,age=None) [T 11.67 P 0.00 B 17.11]
t=5167 A1 observe() -> ok +13t [T 11.62 P 0.00 B 17.09]
t=5176 A0 observe() -> ok +9t [T 11.59 P 0.00 B 17.08]
t=5182 A1 observe() -> ok +6t [T 11.57 P 0.00 B 17.06]
t=5189 A1 move_to(target_zone=1) -> pending +7t STALE(ended,age=None) [T 11.54 P 0.00 B 17.05]
t=5196 A0 observe() -> ok +6t [T 11.52 P 0.00 B 17.04]
t=5204 A1 observe() -> ok +8t [T 11.49 P 0.00 B 17.03]
t=5216 A0 observe() -> ok +12t [T 11.44 P 0.00 B 17.01]
t=5230 A1 observe() -> ok +14t [T 11.39 P 0.00 B 16.98]
t=5240 A0 observe() -> ok +10t [T 11.35 P 0.00 B 16.96]
t=5247 A1 observe() -> ok +7t [T 11.32 P 0.00 B 16.95]
t=5257 A0 observe() -> ok +10t [T 11.29 P 0.00 B 16.94]
t=5267 A1 observe() -> ok +10t [T 11.25 P 0.00 B 16.92]
t=5273 A0 observe() -> ok +6t [T 11.23 P 0.00 B 16.91]
t=5280 A0 deposit(target=0,slot=1) -> success +7t STALE(ended,age=None) [T 14.20 P 0.00 B 16.89]
t=5289 A0 observe() -> ok +8t [T 14.17 P 0.00 B 16.88]
t=5295 A1 observe() -> ok +6t [T 14.14 P 0.00 B 16.87]
t=5304 A0 observe() -> ok +9t [T 14.11 P 0.00 B 16.85]
t=5312 A1 observe() -> ok +8t [T 14.08 P 0.00 B 16.84]
t=5319 A0 observe() -> ok +7t [T 14.05 P 0.00 B 16.83]
t=5327 A1 observe() -> ok +8t [T 14.02 P 0.00 B 16.81]
t=5333 A0 observe() -> ok +6t [T 14.00 P 0.00 B 16.80]
t=5339 A1 observe() -> ok +6t [T 13.98 P 0.00 B 16.79]
t=5347 A0 observe() -> ok +8t [T 13.95 P 0.00 B 16.78]
t=5356 A1 observe() -> ok +9t [T 13.92 P 0.00 B 16.76]
t=5362 A0 observe() -> ok +6t [T 13.89 P 0.00 B 16.75]
t=5368 A1 observe() -> ok +6t [T 13.87 P 0.00 B 16.74]
t=5376 A0 observe() -> ok +8t [T 13.84 P 0.00 B 16.73]
t=5381 A1 observe() -> ok +5t [T 13.82 P 0.00 B 16.72]
t=5387 A0 observe() -> ok +6t [T 13.80 P 0.00 B 16.71]
t=5394 A1 observe() -> ok +7t [T 13.77 P 0.00 B 16.70]
t=5401 A0 observe() -> ok +7t [T 13.75 P 0.00 B 16.69]
t=5408 A0 move_to(target_zone=3) -> pending +7t STALE(ended,age=None) [T 13.72 P 0.00 B 16.67]
t=5419 A1 observe() -> ok +10t [T 13.68 P 0.00 B 16.66]
t=5430 A0 observe() -> ok +11t [T 13.64 P 0.00 B 16.64]
t=5446 A1 observe() -> ok +16t [T 13.58 P 0.00 B 16.61]
t=5454 A1 observe() -> ok +8t [T 13.55 P 0.00 B 16.60]
t=5461 A1 observe() -> ok +7t [T 13.52 P 0.00 B 16.58]
t=5468 A1 gather(resource_type=GeothermalOre) -> started +7t STALE(arrival_bet,age=None) [T 13.49 P 0.00 B 16.57]
t=5478 A0 observe() -> ok +9t [T 13.46 P 0.00 B 16.55]
t=5494 A1 observe() -> ok +16t [T 13.40 P 0.00 B 16.53]
t=5514 A1 move_to(target_zone=0) -> pending +20t STALE(ended,age=None) [T 13.32 P 0.00 B 16.49]
t=5521 A0 observe() -> ok +6t [T 13.30 P 0.00 B 16.48]
t=5528 A1 observe() -> ok +7t [T 13.27 P 0.00 B 16.47]
t=5541 CTRL thinking() -> no_tool_call valid=false +13t [T 13.22 P 0.00 B 16.45]
t=5548 A0 observe() -> ok +7t [T 13.20 P 0.00 B 16.43]
