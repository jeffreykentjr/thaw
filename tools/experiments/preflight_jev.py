#!/usr/bin/env python3
"""Validate TypeSafe credentials and pin the Jev identity without logging a key."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path

import requests


BASE_URL = "https://api.typesafe.ai/v1"


def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="jev-latest")
    parser.add_argument("--base-url", default=BASE_URL)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args()

    key = os.environ.get("TYPESAFE_API_KEY")
    if not key:
        parser.error("TYPESAFE_API_KEY is not set")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    base = args.base_url.rstrip("/")

    models_response = requests.get(
        f"{base}/models", headers={"Authorization": f"Bearer {key}"},
        timeout=args.timeout,
    )
    models_response.raise_for_status()
    catalog = models_response.json()
    models = catalog.get("models") if isinstance(catalog, dict) else None
    if not isinstance(models, list) or not any(
        isinstance(row, dict) and row.get("name") == args.model for row in models
    ):
        raise RuntimeError(f"requested model {args.model!r} is absent from /v1/models")

    body = {
        "state": "Jev integration preflight. Select the explicitly valid choice.",
        "model": args.model,
        "questions": {
            "action": {
                "type": "choice",
                "instructions": "Select valid.",
                "criteria": {"valid": "The required preflight choice", "invalid": "Do not select"},
            }
        },
    }
    response = requests.post(
        f"{base}/systemone", headers=headers, data=canonical(body),
        timeout=args.timeout,
    )
    response.raise_for_status()
    payload = response.json()
    answer = ((payload.get("answers") or {}).get("action") or {})
    probabilities = answer.get("probabilities")
    usage = payload.get("usage")
    if (
        answer.get("type") != "choice"
        or answer.get("choice") != "valid"
        or not isinstance(answer.get("confidence"), (int, float))
        or not isinstance(probabilities, dict)
        or set(probabilities) != {"valid", "invalid"}
        or not isinstance(usage, dict)
        or not all(isinstance(usage.get(name), int)
                   for name in ("input_tokens", "output_tokens"))
        or not isinstance(payload.get("model"), str)
        or not payload.get("model")
    ):
        raise RuntimeError("TypeSafe preflight returned an invalid SystemOne response")
    served_model = payload["model"]
    if args.model.endswith("-latest") and served_model == args.model:
        raise RuntimeError(
            "TypeSafe returned the floating alias rather than an exact served model"
        )

    report = {
        "schema_version": 1,
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "base_url": base,
        "requested_model": args.model,
        "served_model": served_model,
        "request_id": response.headers.get("x-typesafe-request-id"),
        "usage": {
            "input_tokens": usage["input_tokens"],
            "output_tokens": usage["output_tokens"],
        },
        "choice": answer["choice"],
        "catalog": catalog,
        "catalog_sha256": hashlib.sha256(canonical(catalog).encode()).hexdigest(),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Jev preflight passed: requested={args.model} served={served_model}")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
