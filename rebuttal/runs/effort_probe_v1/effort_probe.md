# Effort sizing probe

Turn source: {'trace': 'rebuttal/runs/preflight_amendment1_v1/terra_L1_paused/traces/terra_L1_paused_s0_a1.jsonl.gz', 'step': 216, 'tick': 6064}. Generated 2026-09-03T15:56:07.505221+00:00.
Total probe cost 0.135 USD at Bedrock list.

| model | effort | n | err | p50 ms | mean ms | max ms | out tok | reasoning tok | in tok | cached | USD/call | tool rate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| openai.gpt-5.6-luna | high | 10 | 0 | 1334 | 1480 | 2154 | 116 | 87 | 4705 | 0.90 | 0.00038 | 1.00 |
| openai.gpt-5.6-luna | low | 10 | 0 | 998 | 999 | 1164 | 62 | 34 | 4705 | 0.90 | 0.00031 | 1.00 |
| openai.gpt-5.6-luna | medium | 10 | 0 | 1021 | 1040 | 1224 | 74 | 45 | 4705 | 0.90 | 0.00032 | 1.00 |
| openai.gpt-5.6-luna | none | 10 | 0 | 685 | 686 | 850 | 27 | 0 | 4705 | 0.90 | 0.00026 | 1.00 |
| openai.gpt-5.6-terra | high | 10 | 0 | 1303 | 1337 | 1650 | 91 | 62 | 4705 | 0.90 | 0.00343 | 1.00 |
| openai.gpt-5.6-terra | low | 10 | 0 | 1024 | 1183 | 2372 | 68 | 39 | 4705 | 0.90 | 0.00313 | 1.00 |
| openai.gpt-5.6-terra | medium | 10 | 0 | 1071 | 1094 | 1388 | 68 | 39 | 4705 | 0.90 | 0.00312 | 1.00 |
| openai.gpt-5.6-terra | none | 10 | 0 | 707 | 794 | 1239 | 27 | 0 | 4705 | 0.90 | 0.00259 | 1.00 |
