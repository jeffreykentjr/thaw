## H. HEADER
t=0-950 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f3/s217_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f3 config=latstress_1x arm=replay 8.0Hz effort=low seed=217
t=0-950 outcome=loss survival=950/3500 realized_gap=? cv=? turns: decision=2 dispatch=0 dispatch_all=0 observe=2 clock=0 get_rules=0 no_tool=0 fail=0
t=0-950 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=0/0/0/0 cost_usd=0.002 censored=False infra_excluded=False
t=0-950 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-950 digest_version=1.1 est_tokens=709 compressed=none warnings=0

## M. BUFFER MILESTONES
t=15 0% T=19.6/30 P=24.4/30 B=19.8/30 I=100.0
t=20 10% T=19.5/30 P=24.2/30 B=19.8/30 I=100.0
t=20 20% T=19.5/30 P=24.2/30 B=19.8/30 I=100.0
t=950 thermal first < 25% of max (0.00/30)
t=950 thermal first < 10% of max (0.00/30)
t=950 power first < 25% of max (0.00/30)
t=950 power first < 10% of max (0.00/30)
t=950 thermal OFFLINE until death/horizon | at onset: A0 Z0 noop, A1 Z0 noop:success
t=950 power OFFLINE until death/horizon | at onset: A0 Z0 noop, A1 Z0 noop:success
t=950 integrity first < 100 (0.00)
t=950 integrity floor 0.00
t=950 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=0-950 A0 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 3t of loop 50t) turns={'observe': 1}
t=0-950 A1 SUMMARY cycles=0 slots/trip={} lane_mix={} mean_cycle=?t idle=0t (0% of survival; threshold 3t of loop 50t) turns={'observe': 1}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=5 p90=14 max=14 over 2 turns
t=950 E.2 integrity 100.0->0.0 over 1 steps (declining)
t=950 E.3 thermal OFFLINE (buffer 0.00) | agents: A0 Z0 noop, A1 Z0 noop:success
t=950 E.4 power OFFLINE (buffer 0.00) | agents: A0 Z0 noop, A1 Z0 noop:success
t=955 E.5 terminal_state -> terminal_loss
t=955 E.6 LATENCY SPIKE: one call advanced 935 ticks (inference_wall_ms=None) before terminal_state -> terminal_loss
t=15-950 TERMINAL SEGMENT (last 2 decision turns):
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=20 A1 observe() -> ok +5t [T 19.52 P 24.21 B 19.78]

## C. CONTROLLER TURN USE
t=0-350 dispatch=0 observe=2 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=350-700 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=700-1050 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=15-20 longest consecutive observe run: 2 turns, 5 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=15 A0 observe() -> ok +14t [T 19.64 P 24.41 B 19.83]
t=20 A1 observe() -> ok +5t [T 19.52 P 24.21 B 19.78]
