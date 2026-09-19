## H. HEADER
t=0-2 unit_id=corrected-phase12-llm-1x-v1/luna_L0_paused/s1_a1 model=openai.gpt-5.6-luna condition=luna_L0_paused config=level0_1x arm=paused effort=? seed=1
t=0-2 outcome=provider_failure survival=2/18000 realized_gap=? cv=? turns: decision=3 dispatch=1 dispatch_all=1 observe=2 clock=0 get_rules=0 no_tool=0 fail=0
t=0-2 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=0.035 censored=None infra_excluded=True
t=0-2 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-2 digest_version=1.1 est_tokens=599 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=1 biofilter first < 25% of max (20.00/100)
t=1 integrity floor 100.00
t=2 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=2 A0.C1 Z0>Z1 ?t | ABORTED no gather | turns: 1 dispatch, 0 observe, 0 clock, 0 fail
t=0-2 A0 SUMMARY cycles=1 slots/trip={0: 1} lane_mix={} mean_cycle=0t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1, 'move_to': 1}
t=0-2 A1 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1}

## E. EVENT LOG
t=1 E.1 request_retries=1 on observe
t=1 E.2 conversation_reset (not tied to a compaction row)
t=2 E.3 provider_request -> provider_failure
t=2 E.4 final_state -> provider_failure
t=0-2 TERMINAL SEGMENT (last 3 decision turns):
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
t=1-2 LAST DISPATCHES (last 1 dispatch turns incl. failed, may overlap the segment above):
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=1 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:1
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A0 move_to(target_zone=1) -> pending [T 19.99 P 24.99 B 20.00]
