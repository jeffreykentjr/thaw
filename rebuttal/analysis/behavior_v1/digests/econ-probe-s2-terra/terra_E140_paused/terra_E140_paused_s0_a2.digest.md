## H. HEADER
t=0 unit_id=econ-probe-s2-terra/terra_E140_paused/s0_a2 model=openai.gpt-5.6-terra condition=terra_E140_paused config=econ_m140_1x arm=paused effort=low seed=0
t=0 outcome=provider_failure survival=0/18000 realized_gap=? cv=? turns: decision=0 dispatch=0 dispatch_all=0 observe=0 clock=0 get_rules=0 no_tool=0 fail=0
t=0 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=0/0/0/0 cost_usd=0.000 censored=False infra_excluded=True
t=0 tick_compression=2.0 gather=15 process=30 speed=0.5 slots=4 loop~500t lanes=T:20/100@0.0052499999999999995 P:25/100@0.008610000000000001 B:20/100@0.0024149999999999996
t=0 digest_version=1.1 est_tokens=357 compressed=none warnings=0

## M. BUFFER MILESTONES
t=0 0% T=20.0/100 P=25.0/100 B=20.0/100 I=100.0
t=0 thermal first < 25% of max (19.99/100)
t=0 power first < 25% of max (24.99/100)
t=0 biofilter first < 25% of max (20.00/100)
t=0 integrity floor 100.00
t=0 horizon reached (provider_failure)

## T. TRIP/CYCLE TABLE
t=0 no dispatches recorded

## E. EVENT LOG
t=0 E.1 provider_request -> provider_failure
t=0 E.2 final_state -> provider_failure
t=0 TERMINAL SEGMENT (last 0 decision turns):

## C. CONTROLLER TURN USE
t=0-1800 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=0 (empty)
