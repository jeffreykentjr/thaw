## H. HEADER
t=0-950 unit_id=seed-p_luna_lat/luna_LATSTRESS_replay_f4/s240_a1 model=openai.gpt-5.6-luna condition=luna_LATSTRESS_replay_f4 config=latstress_1x arm=replay 16.0Hz effort=low seed=240
t=0-950 outcome=loss survival=950/3500 realized_gap=22.33 cv=0.48 turns: decision=7 dispatch=4 dispatch_all=4 observe=3 clock=0 get_rules=0 no_tool=0 fail=0
t=0-950 compactions=0 (summary capped 0, unavailable 0) deposits by 2000/4000/8000/final=0/0/0/0 cost_usd=0.005 censored=False infra_excluded=False
t=0-950 tick_compression=3.0 gather=3 process=5 speed=9.0 slots=4 loop~50t lanes=T:20/30@0.024 P:25/30@0.03936 B:20/30@0.01104
t=0-950 digest_version=1.1 est_tokens=1159 compressed=none warnings=0

## M. BUFFER MILESTONES
t=29 0% T=19.3/30 P=23.9/30 B=19.7/30 I=100.0
t=126 10% T=17.0/30 P=20.0/30 B=18.6/30 I=100.0
t=126 20% T=17.0/30 P=20.0/30 B=18.6/30 I=100.0
t=950 thermal first < 25% of max (0.00/30)
t=950 thermal first < 10% of max (0.00/30)
t=950 power first < 25% of max (0.00/30)
t=950 power first < 10% of max (0.00/30)
t=950 thermal OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z3 gather:started
t=950 power OFFLINE until death/horizon | at onset: A0 Z1 gather, A1 Z3 gather:started
t=950 integrity first < 100 (0.00)
t=950 integrity floor 0.00
t=950 DEATH killing lane(s): thermal, power

## T. TRIP/CYCLE TABLE
t=59-950 A0.C1 Z0>Z1 28t | gather x1 node7 ore | idle 33t in 1 spans (long: t=74-107) | turns: 2 dispatch, 1 observe, 0 clock, 0 fail
t=0-950 A0 SUMMARY cycles=1 slots/trip={1: 1} lane_mix={'thermal': 1} mean_cycle=891t idle=33t (3.5% of survival; threshold 3t of loop 50t) turns={'observe': 2, 'move_to': 1, 'gather': 1}
t=71-950 A1.C1 Z0>Z3 16t | gather x1 node10 cryo | idle 43t in 1 spans (long: t=82-125) | turns: 2 dispatch, 0 observe, 0 clock, 0 fail
t=0-950 A1 SUMMARY cycles=1 slots/trip={1: 1} lane_mix={'power': 1} mean_cycle=879t idle=43t (4.5% of survival; threshold 3t of loop 50t) turns={'observe': 1, 'move_to': 1, 'gather': 1}

## E. EVENT LOG
t=0 E.1 latency_advanced_ticks p50=16 p90=28 max=28 over 7 turns
t=0 E.2 STALE-basis dispatches: 1/4 dispatch turns (basis action already ended: 0; arrival bets while basis showed en route: 1; failed among stale: 0; basis age p50=54 max=54 ticks). Per-dispatch flags are in the step list.
t=950 E.3 integrity 100.0->0.0 over 1 steps (declining)
t=950 E.4 thermal OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=950 E.5 power OFFLINE (buffer 0.00) | agents: A0 Z1 gather, A1 Z3 gather:started
t=953 E.6 terminal_state -> terminal_loss
t=953 E.7 LATENCY SPIKE: one call advanced 827 ticks (inference_wall_ms=None) before terminal_state -> terminal_loss
t=29-950 TERMINAL SEGMENT (last 7 decision turns):
t=29 A0 observe() -> ok +28t [T 19.30 P 23.86 B 19.68]
t=42 A1 observe() -> ok +13t [T 18.99 P 23.35 B 19.54]
t=58 A0 move_to(target_zone=1) -> pending +16t [T 18.58 P 22.68 B 19.35]
t=70 A1 move_to(target_zone=3) -> pending +11t [T 18.30 P 22.21 B 19.22]
t=87 A0 observe() -> ok +16t [T 17.91 P 21.58 B 19.04]
t=107 A0 gather(resource_node=7) -> started +20t [T 17.41 P 20.75 B 18.81]
t=125 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=54) [T 16.98 P 20.04 B 18.61]
t=58-950 LAST DISPATCHES (last 4 dispatch turns incl. failed, may overlap the segment above):
t=58 A0 move_to(target_zone=1) -> pending +16t [T 18.58 P 22.68 B 19.35]
t=70 A1 move_to(target_zone=3) -> pending +11t [T 18.30 P 22.21 B 19.22]
t=107 A0 gather(resource_node=7) -> started +20t [T 17.41 P 20.75 B 18.81]
t=125 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=54) [T 16.98 P 20.04 B 18.61]

## C. CONTROLLER TURN USE
t=0-350 dispatch=4 observe=3 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance A0:2 A1:2
t=350-700 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=700-1050 dispatch=0 observe=0 wait_for=0 advance_ticks=0 get_rules=0 no_tool=0 fail=0 | dispatch balance -
t=29-42 longest consecutive observe run: 2 turns, 13 ticks
t=0 no repeated same-args failure run

## S. COMPACTION SUMMARIES
t=0 no compactions

## X. STEP LIST
t=29 A0 observe() -> ok +28t [T 19.30 P 23.86 B 19.68]
t=42 A1 observe() -> ok +13t [T 18.99 P 23.35 B 19.54]
t=58 A0 move_to(target_zone=1) -> pending +16t [T 18.58 P 22.68 B 19.35]
t=70 A1 move_to(target_zone=3) -> pending +11t [T 18.30 P 22.21 B 19.22]
t=87 A0 observe() -> ok +16t [T 17.91 P 21.58 B 19.04]
t=107 A0 gather(resource_node=7) -> started +20t [T 17.41 P 20.75 B 18.81]
t=125 A1 gather(resource_node=10) -> started +17t STALE(arrival_bet,age=54) [T 16.98 P 20.04 B 18.61]
