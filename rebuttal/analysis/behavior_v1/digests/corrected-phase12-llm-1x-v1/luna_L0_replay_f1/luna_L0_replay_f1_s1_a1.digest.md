## H. HEADER
t=0-1092 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s1_a1 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=1
t=0-1092 outcome=provider_failure survival=1092/18000 realized_gap=179.00 cv=? turns: decision=4 dispatch=2 dispatch_all=2 observe=2 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1092 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=0.052 censored=None infra_excluded=True
t=0-1092 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-1092 digest_version=1.1 est_tokens=708 compressed=none warnings=0

## M. BUFFER MILESTONES
t=78 0% T=19.7/100 P=24.5/100 B=19.9/100 I=100.0
t=78 thermal first < 25% of max (19.71/100)
t=78 power first < 25% of max (24.52/100)
t=78 biofilter first < 25% of max (19.87/100)
t=78 integrity floor 100.00
t=1092 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=357-1092 A0.C1 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1092 A0 SUMMARY cycles=1 slots/trip={0: 1} lane_mix={} mean_cycle=735t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1, 'move_to': 1}
t=536-1092 A1.C1 Z0>Z3 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-1092 A1 SUMMARY cycles=1 slots/trip={0: 1} lane_mix={} mean_cycle=556t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1, 'move_to': 1}

## E. EVENT LOG
t=356 E.1 conversation_reset (not tied to a compaction row)
t=1092 E.2 provider_request -> provider_failure
t=1092 E.3 final_state -> provider_failure
t=78-1092 TERMINAL SEGMENT (last 4 decision turns):
t=78 A0 observe() -> ok +77t [T 19.71 P 24.52 B 19.87]
t=223 A1 observe() -> ok +145t [T 19.16 P 23.63 B 19.62]
t=356 A0 move_to(target_zone=1) -> pending +133t [T 18.66 P 22.80 B 19.38]
t=535 A1 move_to(target_zone=3) -> pending +178t [T 17.99 P 21.70 B 19.08]
t=356-1092 LAST DISPATCHES (last 2 dispatch turns incl. failed, may overlap the segment above):
t=356 A0 move_to(target_zone=1) -> pending +133t [T 18.66 P 22.80 B 19.38]
t=535 A1 move_to(target_zone=3) -> pending +178t [T 17.99 P 21.70 B 19.08]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=2 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1 A1:1
t=78-223 longest consecutive observe run: 2 turns, 145 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=78 A0 observe() -> ok +77t [T 19.71 P 24.52 B 19.87]
t=223 A1 observe() -> ok +145t [T 19.16 P 23.63 B 19.62]
t=356 A0 move_to(target_zone=1) -> pending +133t [T 18.66 P 22.80 B 19.38]
t=535 A1 move_to(target_zone=3) -> pending +178t [T 17.99 P 21.70 B 19.08]
