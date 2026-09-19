## H. HEADER
t=0-1182 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s2_a1 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=2
t=0-1182 outcome=provider_failure survival=1182/18000 realized_gap=? cv=? turns: decision=2 dispatch=0 dispatch_all=0 observe=2 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1182 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=0.024 censored=None infra_excluded=True
t=0-1182 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-1182 digest_version=1.1 est_tokens=519 compressed=none warnings=0

## M. BUFFER MILESTONES
t=329 0% T=18.8/100 P=23.0/100 B=19.4/100 I=100.0
t=329 thermal first < 25% of max (18.77/100)
t=329 power first < 25% of max (22.98/100)
t=329 biofilter first < 25% of max (19.43/100)
t=329 integrity floor 100.00
t=1182 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=0-1182 A0 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1}
t=0-1182 A1 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1}

## E. EVENT LOG
t=329 E.1 request_retries=1 on observe
t=627 E.2 request_retries=1 on observe
t=1182 E.3 provider_request -> provider_failure
t=1182 E.4 final_state -> provider_failure
t=329-1182 TERMINAL SEGMENT (last 2 decision turns):
t=329 A0 observe() -> ok +328t [T 18.77 P 22.98 B 19.43]
t=627 A1 observe() -> ok +298t [T 17.65 P 21.14 B 18.92]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=0 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=329-627 longest consecutive observe run: 2 turns, 298 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=329 A0 observe() -> ok +328t [T 18.77 P 22.98 B 19.43]
t=627 A1 observe() -> ok +298t [T 17.65 P 21.14 B 18.92]
