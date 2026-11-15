"""Write the three synthetic delay pools of the 2026-11 rebuttal, one file per model.

Values are identical across models; only model and controller change.
c125  one tick per call at charge rate 8 (0.125 s x 8 = 1.0, no carry)
u750  4.5 to 7.5 ticks per call at rate 8 (uniform grid)
u1500 9 to 15 ticks per call at rate 8 (uniform grid)
"""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
MODELS = {
    "terra": "openai.gpt-5.6-terra",
    "luna": "openai.gpt-5.6-luna",
    "nemotron": "nvidia.nemotron-super-3-120b",
    "opus55": "global.anthropic.claude-opus-5-5",
}
POOLS = {
    "c125": [125.0],
    "u750": [562.5 + 0.5 * k for k in range(751)],
    "u1500": [1125.0 + 1.0 * k for k in range(751)],
}
for name, values in POOLS.items():
    digest = hashlib.sha256(
        json.dumps(values, separators=(",", ":")).encode("utf-8")).hexdigest()
    for controller, model in MODELS.items():
        payload = {
            "schema_version": 1,
            "kind": "injected_latency_draws",
            "model": model,
            "controller": controller,
            "level": "LATSTRESS",
            "source_run": f"synthetic:{name}",
            "source_condition_id": f"synthetic:{name}",
            "n": len(values),
            "values_ms": values,
            "values_sha256": digest,
        }
        (OUT / f"injected_latency_{controller}_{name}.json").write_text(
            json.dumps(payload) + "\n")
    print(name, len(values), digest)
