# Frontier matrix commands

The frontier matrix calls hosted models and costs money; test the path with the
fake provider first (`docs/reboot/running.md`). It runs these four conditions:

```bash
for condition in \
  terra_60hz_complete \
  terra_60hz_synchronous_complete \
  luna_60hz_complete \
  qwen4b_60hz_complete
do
  .venv/bin/python tools/rebuttal/run_frontier_matrix.py \
    --out-dir rebuttal/runs/frontier_n10_v1 \
    --condition "$condition"
done
```
