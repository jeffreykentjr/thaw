## H. HEADER
t=0-813 unit_id=corrected-phase12-llm-1x-v1/luna_L0_replay_f1/s2_a4 model=openai.gpt-5.6-luna condition=luna_L0_replay_f1 config=level0_1x arm=replay 3.0Hz effort=? seed=2
t=0-813 outcome=provider_failure survival=813/18000 realized_gap=? cv=? turns: decision=1 dispatch=0 dispatch_all=0 observe=1 clock=0 get_rules=0 no_tool=0 fail=0
t=0-813 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=0.008 censored=None infra_excluded=True
t=0-813 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.006150000000000001 B:20/100@0.001725
t=0-813 digest_version=1.1 est_tokens=441 compressed=none warnings=0

## M. BUFFER MILESTONES
t=258 0% T=19.0/100 P=23.4/100 B=19.6/100 I=100.0
t=258 thermal first < 25% of max (19.03/100)
t=258 power first < 25% of max (23.41/100)
t=258 biofilter first < 25% of max (19.56/100)
t=258 integrity floor 100.00
t=813 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=0-813 A0 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1}

## E. EVENT LOG
t=258 E.1 request_retries=1 on observe
t=813 E.2 provider_request -> provider_failure
t=813 E.3 final_state -> provider_failure
t=258-813 TERMINAL SEGMENT (last 1 decision turns):
t=258 A0 observe() -> ok +257t [T 19.03 P 23.41 B 19.56]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=0 observe=1 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=258 longest consecutive observe run: 1 turns, 0 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=258 A0 observe() -> ok +257t [T 19.03 P 23.41 B 19.56]
