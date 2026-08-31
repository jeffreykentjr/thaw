"""Automatic S3 preservation of experiment out-dirs.

The campaign runner writes each run into an out-dir (summary.jsonl,
manifest.json, analysis/, and the bulk logs/, traces/, attempts/,
runner_logs/ subdirs, most of which are gitignored). This module backs that
whole out-dir up to S3 so the gitignored bulk survives without a human
remembering to archive it.

Two properties are the safety contract:

1. Opt-in by presence. When no bucket is configured the push is a silent
   no-op, so CI and offline dev (which have no AWS creds) are unaffected.
   "Automatic" means: when the launch environment sets THAW_S3_BUCKET, every
   run self-preserves with no extra step.

2. Non-fatal, always. The push NEVER crashes or fails a run. Any error (aws
   CLI missing, expired creds, network failure, non-zero exit) is caught,
   logged as a clear warning to stderr, and swallowed. A run that produced
   data still exits normally even if the upload fails, because the data is
   already safe on local disk; S3 is a backup.

Key layout matches the existing manual archive:

    s3://<bucket>/<prefix>/<phase>/<run-dir-name>/...

where <prefix> defaults to "thaw-experiments", <phase> is derived from the
batch_id, and <run-dir-name> is the out-dir basename. `aws s3 sync` is
idempotent, so concurrent detached runners sharing one out-dir can each sync
safely.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def phase_from_batch_id(batch_id: str | None) -> str:
    """Derive the archive phase segment from a batch_id.

    "phase1..." -> "phase1", "phase2..." -> "phase2", anything else -> "misc".
    This mirrors the manual archive layout so auto-pushed runs sit alongside
    the manually archived phase1/phase2 runs.
    """
    batch_id = batch_id or ""
    if batch_id.startswith("phase1"):
        return "phase1"
    if batch_id.startswith("phase2"):
        return "phase2"
    if batch_id.startswith("phase3") or "phase3" in batch_id:
        return "phase3"
    return "misc"


def s3_destination_uri(bucket: str, prefix: str | None, phase: str,
                       run_name: str, batch_id: str | None = None) -> str:
    """Build the canonical s3:// directory URI for a run's backup.

    Returns a trailing-slash URI (an S3 "directory" prefix) suitable both as
    the `aws s3 sync` destination and as the manifest provenance record.
    """
    segments = [
        segment
        for segment in (
            (prefix or "").strip("/"), phase, (batch_id or "").strip("/"),
            run_name,
        )
        if segment
    ]
    return f"s3://{bucket}/" + "/".join(segments) + "/"


def build_sync_command(out_dir: Path, dest_uri: str,
                       profile: str | None, region: str | None) -> list[str]:
    """Assemble the `aws s3 sync <out_dir> <dest_uri>` command.

    --profile / --region are appended only when supplied, so the default AWS
    resolution chain still applies when they are absent.
    """
    cmd = ["aws", "s3", "sync", str(out_dir), dest_uri]
    if profile:
        cmd += ["--profile", profile]
    if region:
        cmd += ["--region", region]
    return cmd


# A generous ceiling on the sync so a hung `aws s3 sync` (network stall,
# credential-endpoint hang) cannot pin the runner. The push runs in the
# run-end finally block, and a runner that never exits never releases its
# per-condition flock, blocking any resume of that condition -- so bounding
# the call is part of the non-fatal contract. 30 min far exceeds a normal
# ~100 MB sync while still capping a true hang.
DEFAULT_SYNC_TIMEOUT_SECONDS = 1800


def sync_dir_to_s3(out_dir, bucket: str | None, prefix: str | None,
                   phase: str, profile: str | None = None,
                   region: str | None = None,
                   batch_id: str | None = None,
                   timeout: float = DEFAULT_SYNC_TIMEOUT_SECONDS) -> bool:
    """Sync out_dir to s3://<bucket>/<prefix>/<phase>/<basename>/ .

    Returns True on a successful sync, False on any handled failure or when
    no bucket is configured. NEVER raises and NEVER hangs the caller: every
    error path is caught and reported to stderr, and the subprocess is bounded
    by `timeout` so a failed or stalled backup cannot fail or pin the
    experiment.
    """
    if not bucket:
        # Opt-in by presence: no bucket configured -> silent no-op.
        return False

    out_dir = Path(out_dir)
    dest_uri = s3_destination_uri(
        bucket, prefix, phase, out_dir.name, batch_id=batch_id
    )
    cmd = build_sync_command(out_dir, dest_uri, profile, region)

    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
    except subprocess.TimeoutExpired:
        print(
            f"warning: S3 preservation to {dest_uri} timed out after "
            f"{timeout:.0f}s and was abandoned; out-dir {out_dir} remains on "
            "local disk only",
            file=sys.stderr,
        )
        return False
    except FileNotFoundError:
        print(
            "warning: S3 preservation skipped: aws CLI not found on PATH; "
            f"out-dir {out_dir} remains on local disk only",
            file=sys.stderr,
        )
        return False
    except Exception as exc:  # pragma: no cover - defensive catch-all
        # A backup must never crash a run that already produced data.
        print(
            f"warning: S3 preservation failed ({exc!r}); out-dir {out_dir} "
            "remains on local disk only",
            file=sys.stderr,
        )
        return False

    if result.returncode != 0:
        stderr = (result.stderr or "").strip()
        print(
            f"warning: S3 preservation to {dest_uri} failed "
            f"(aws s3 sync exit {result.returncode}); out-dir {out_dir} "
            "remains on local disk only."
            + (f" aws stderr:\n{stderr}" if stderr else ""),
            file=sys.stderr,
        )
        return False

    print(
        f"S3 preservation: synced {out_dir} -> {dest_uri}",
        file=sys.stderr,
    )
    return True
