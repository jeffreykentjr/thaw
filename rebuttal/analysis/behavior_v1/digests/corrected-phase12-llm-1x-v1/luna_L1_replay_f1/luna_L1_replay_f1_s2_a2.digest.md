## H. HEADER
t=0-899 unit_id=corrected-phase12-llm-1x-v1/luna_L1_replay_f1/s2_a2 model=openai.gpt-5.6-luna condition=luna_L1_replay_f1 config=level1_1x arm=replay 3.0Hz effort=? seed=2
t=0-899 outcome=provider_failure survival=899/18000 realized_gap=? cv=? turns: decision=2 dispatch=0 dispatch_all=0 observe=2 clock=0 get_rules=0 no_tool=0 fail=0
t=0-899 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=0.024 censored=None infra_excluded=True
t=0-899 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-899 digest_version=1.1 est_tokens=503 compressed=none warnings=0

## M. BUFFER MILESTONES
t=78 0% T=19.7/100 P=24.4/100 B=19.9/100 I=100.0
t=78 thermal first < 25% of max (19.71/100)
t=78 power first < 25% of max (24.38/100)
t=78 biofilter first < 25% of max (19.87/100)
t=78 integrity floor 100.00
t=899 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=0-899 A0 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1}
t=0-899 A1 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1}

## E. EVENT LOG
t=342 E.1 request_retries=1 on observe
t=899 E.2 provider_request -> provider_failure
t=899 E.3 final_state -> provider_failure
t=78-899 TERMINAL SEGMENT (last 2 decision turns):
t=78 A0 observe() -> ok +77t [T 19.71 P 24.38 B 19.87]
t=342 A1 observe() -> ok +264t [T 18.72 P 22.27 B 19.41]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=0 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=78-342 longest consecutive observe run: 2 turns, 264 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=78 A0 observe() -> ok +77t [T 19.71 P 24.38 B 19.87]
t=342 A1 observe() -> ok +264t [T 18.72 P 22.27 B 19.41]
