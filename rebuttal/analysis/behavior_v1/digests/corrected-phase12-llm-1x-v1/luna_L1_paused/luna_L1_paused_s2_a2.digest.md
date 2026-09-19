## H. HEADER
t=0-1 unit_id=corrected-phase12-llm-1x-v1/luna_L1_paused/s2_a2 model=openai.gpt-5.6-luna condition=luna_L1_paused config=level1_1x arm=paused effort=? seed=2
t=0-1 outcome=provider_failure survival=1/18000 realized_gap=? cv=? turns: decision=2 dispatch=0 dispatch_all=0 observe=2 clock=0 get_rules=0 no_tool=0 fail=0
t=0-1 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=0.025 censored=None infra_excluded=True
t=0-1 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-1 digest_version=1.1 est_tokens=484 compressed=none warnings=0

## M. BUFFER MILESTONES
t=1 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=1 thermal first < 25% of max (20.00/100)
t=1 power first < 25% of max (24.99/100)
t=1 biofilter first < 25% of max (20.00/100)
t=1 integrity floor 100.00
t=1 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=0-1 A0 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1}
t=0-1 A1 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 25t of loop 500t) turns={'observe': 1}

## E. EVENT LOG
t=0 E.1 request_retries=1 on observe
t=1 E.2 provider_request -> provider_failure
t=1 E.3 final_state -> provider_failure
t=0-1 TERMINAL SEGMENT (last 2 decision turns):
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]

## C. CONTROLLER TURN USE
t=0-1800 dispatch=0 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=0-1 longest consecutive observe run: 2 turns, 1 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 A0 observe() -> ok [T 20.00 P 24.99 B 20.00]
t=1 A1 observe() -> ok [T 20.00 P 24.99 B 20.00]
