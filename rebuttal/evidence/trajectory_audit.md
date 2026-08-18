# Historical Trajectory and Reward Audit

This artifact is a historical descriptive case study. Its frontier runs come
from `frontier_matrix`, not the fresh `frontier-n10-v1` batch, and are excluded
from the systematic audit and reliability sample.

## Historical frontier case study

Historical median Terra 60 Hz run: seed 2, 57 calls, terminal tick 4378, reward 1.66, 4 successful deposits.
Subsystem first-zero ticks: {"power": 3392}. Integrity threshold ticks: {"0": 4378, "25": 4150, "50": 3938, "75": 3656}.
Action counts: {"deposit": 6, "gather": 7, "move_to": 14, "observe": 24, "process": 6}.

## Historical continuous vs paused-clock descriptive comparison

- Historical seed 0: first observation ticks continuous=[7, 11], paused=[1, 1].
- Historical seed 1: first observation ticks continuous=[7, 10], paused=[1, 1].
- Historical seed 2: first observation ticks continuous=[7, 10], paused=[1, 1].

## Historical terminal paused-clock descriptive comparison

- Historical seed 0: continuous loss at 4375 ticks with 4 deposits; paused loss at 4727 ticks with 12 deposits (+352 ticks).
- Historical seed 1: continuous loss at 4378 ticks with 4 deposits; paused loss at 5435 ticks with 14 deposits (+1057 ticks).
- Historical seed 2: continuous loss at 4378 ticks with 4 deposits; paused loss at 4731 ticks with 13 deposits (+353 ticks).
- Historical SOP comparison: continuous loss at 4729 ticks with 3 deposits; paused loss at 5263 ticks with 11 deposits (+534 ticks).
- Pausing improved productivity in these historical runs but did not produce wins, so latency is not sufficient to explain outcomes.

## Historical reward alignment

| Run/step | n | reward-survival r | reward-deposit r | highest reward (reward/survival/deposits) | longest survival |
|---|---:|---:|---:|---|---|
| qwen_qwen3p5_27b__route_interconnected__3p0hz__20260503T162310Z / 0 | 10 | 0.990 | 0.988 | 76.14/27986/179 | 76.14/27986/179 |
| qwen_qwen3p5_27b__route_interconnected__3p0hz__20260504T064526Z / 0 | 10 | 0.985 | 0.997 | 75.35/28616/176 | 68.50/28770/169 |
| qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z / 0 | 10 | 0.984 | 0.988 | 36.00/20243/87 | 36.00/20243/87 |
| qwen_qwen3p5_4b__route_interconnected__3p0hz__20260503T162356Z / 9 | 10 | 0.971 | 0.997 | 33.80/18805/78 | 33.80/18805/78 |
| qwen_qwen3p5_4b__route_phased__4p0hz__20260501T182413Z / 0 | 15 | 0.621 | 0.835 | 3.66/4728/9 | 3.15/5431/9 |
| qwen_qwen3p5_4b__route_phased__4p0hz__20260501T182413Z / 9 | 15 | 0.246 | 0.811 | 3.25/4022/8 | 3.24/5436/9 |

The historical audit checks scalar alignment and representative transcripts; it does not prove that the shaped reward is exploit-free. In particular, weak reward-survival alignment should be reported as a limitation rather than as evidence of a strong learned policy.
