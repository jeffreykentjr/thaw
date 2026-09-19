## H. HEADER
t=0-560 unit_id=corrected-phase12-llm-1x-v1/luna_L1_replay_f1/s1_a7 model=openai.gpt-5.6-luna condition=luna_L1_replay_f1 config=level1_1x arm=replay 3.0Hz effort=? seed=1
t=0-560 outcome=provider_failure survival=560/18000 realized_gap=? cv=? turns: decision=0 dispatch=0 dispatch_all=0 observe=0 clock=0 get_rules=0 no_tool=0 fail=0
t=0-560 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=?/?/?/? cost_usd=0.000 censored=None infra_excluded=True
t=0-560 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.00375 P:25/100@0.007995000000000002 B:20/100@0.001725
t=0-560 digest_version=1.1 est_tokens=362 compressed=none warnings=0

## M. BUFFER MILESTONES
t=560 0% T=17.9/100 P=20.5/100 B=19.0/100 I=100.0
t=560 thermal first < 25% of max (17.90/100)
t=560 power first < 25% of max (20.52/100)
t=560 biofilter first < 25% of max (19.03/100)
t=560 integrity floor 100.00
t=560 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=0 no dispatches recorded

## E. EVENT LOG
t=560 E.1 provider_request -> provider_failure
t=560 E.2 final_state -> provider_failure
t=560 TERMINAL SEGMENT (last 0 decision turns):

## C. CONTROLLER TURN USE
t=0-1800 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 (empty)
