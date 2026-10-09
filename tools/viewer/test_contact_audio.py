"""Offline contact candidates are bounded, reproducible and safe to stage."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import wave

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stage_contact_audio as audio


@pytest.mark.parametrize("profile", audio.PROFILES)
def test_contacts_are_finite_short_transients_with_safe_pcm_peaks(profile):
    samples = audio.normalized(audio.contact(profile, 42))
    assert 0.15 <= len(samples) / audio.RATE <= 0.5
    assert np.isfinite(samples).all()
    assert samples[0] == 0
    assert np.argmax(np.abs(samples)) / audio.RATE < 0.1
    start_power = np.mean(np.square(samples[:4410]))
    tail_power = np.mean(np.square(samples[-1764:]))
    assert tail_power < start_power / 100
    encoded = np.frombuffer(audio.pcm(samples), dtype="<i2").astype(float) / 32767
    assert np.max(np.abs(encoded)) <= 10 ** (-1 / 20) + 1 / 32767
    assert -21 < audio.short_term_db(encoded) <= -14.9


def test_seed_repeats_exact_pcm_and_profiles_have_distinct_spectral_bodies():
    centroids = {}
    for profile in audio.PROFILES:
        first = audio.normalized(audio.contact(profile, 42))
        assert audio.pcm(first) == audio.pcm(audio.normalized(audio.contact(profile, 42)))
        assert audio.pcm(first) != audio.pcm(audio.normalized(audio.contact(profile, 43)))
        spectrum = np.abs(np.fft.rfft(first)) ** 2
        frequencies = np.fft.rfftfreq(len(first), 1 / audio.RATE)
        centroids[profile] = np.sum(spectrum * frequencies) / spectrum.sum()
    assert centroids["biological"] < centroids["ore"] * 0.7
    assert centroids["ore"] < centroids["crystal"] * 0.7


@pytest.mark.parametrize("bad", [
    np.zeros(9000), np.full(9000, np.nan), np.full(9000, np.inf),
    np.zeros((2, 9000)), np.ones(10), np.ones(30000),
])
def test_invalid_waveforms_are_rejected(bad):
    with pytest.raises(ValueError):
        audio.normalized(bad)


def test_late_peak_and_sustained_signal_are_not_accepted_as_contact():
    late = np.zeros(12000)
    late[-1000:] = 1
    sustained = np.sin(np.arange(12000) * 0.2)
    for bad in (late, sustained):
        with pytest.raises(ValueError, match="peak.*decay"):
            audio.normalized(bad)


@pytest.mark.parametrize("scale", [1e6, 1e300])
def test_overlarge_valid_transient_is_scaled_instead_of_clipped(scale):
    samples = audio.normalized(audio.contact("crystal", 1) * scale)
    assert np.max(np.abs(samples)) <= 10 ** (-1 / 20) + 1e-12
    assert np.isfinite(samples).all()


@pytest.fixture
def encoder(monkeypatch):
    commands = []
    monkeypatch.setattr(audio.subprocess, "check_output", lambda *args, **kwargs: "ffmpeg test fixture\n")
    def encode(command, **kwargs):
        assert "-n" in command and "-nostdin" in command
        assert kwargs["check"] is True and kwargs["timeout"] == 20
        path = Path(command[-1])
        assert not path.exists()
        path.write_bytes(b"fixture encoded candidate")
        commands.append(command)
    monkeypatch.setattr(audio.subprocess, "run", encode)
    monkeypatch.setattr(audio, "decoded_samples", lambda path, oversample=1:
                        audio.normalized(audio.contact(Path(path).stem.removeprefix("contact_"), 42)))
    return commands


def test_staging_writes_mono_pcm_and_records_candidates_without_runtime_registration(tmp_path, encoder):
    out = tmp_path / "new-candidates"
    result = audio.stage(out, 42)
    assert result["status"] == "staged" and len(encoder) == 3
    assert set(result["clips"]) == {"crystal", "ore", "biological"}
    for profile, info in result["clips"].items():
        with wave.open(str(out / f"contact_{profile}.wav")) as stream:
            assert (stream.getnchannels(), stream.getsampwidth(), stream.getframerate()) == (1, 2, 44100)
            assert stream.getnframes() == info["frames"]
            assert stream.readframes(stream.getnframes()) == audio.pcm(audio.normalized(audio.contact(profile, 42)))
    assert json.loads((out / "recipe.json").read_text())["status"] == "staged"


@pytest.mark.parametrize("kind", ["directory", "file", "broken-link"])
def test_existing_destinations_are_preserved_without_starting_encoder(tmp_path, kind, monkeypatch):
    out = tmp_path / "existing"
    if kind == "directory":
        out.mkdir()
        marker = out / "keep"
        marker.write_bytes(b"original")
    elif kind == "file":
        out.write_bytes(b"original")
    else:
        out.symlink_to(tmp_path / "absent")
    monkeypatch.setattr(audio.subprocess, "check_output", lambda *a, **k: pytest.fail("encoder started"))
    with pytest.raises(FileExistsError, match="refusing existing"):
        audio.stage(out)
    if kind == "directory":
        assert list(out.iterdir()) == [marker] and marker.read_bytes() == b"original"
    elif kind == "file":
        assert out.read_bytes() == b"original"
    else:
        assert out.is_symlink() and not (tmp_path / "absent").exists()


@pytest.mark.parametrize("seed", [-1, 2**32, "1", True])
def test_invalid_seed_does_not_create_output(tmp_path, seed):
    out = tmp_path / "out"
    with pytest.raises(ValueError, match="seed"):
        audio.stage(out, seed)
    assert not out.exists()


@pytest.mark.parametrize("failure", ["encoder", "timeout"])
def test_failed_encoder_preserves_failure_and_refuses_retry_over_prefix(tmp_path, encoder, monkeypatch, failure):
    def fail(command, **kwargs):
        error = (subprocess.TimeoutExpired(command, 20) if failure == "timeout"
                 else subprocess.CalledProcessError(7, command))
        raise error
    monkeypatch.setattr(audio.subprocess, "run", fail)
    out = tmp_path / "failed"
    with pytest.raises(subprocess.SubprocessError):
        audio.stage(out)
    record = json.loads((out / "recipe.json").read_text())
    assert record["status"] == "failed" and record["error"]
    assert (out / "contact_crystal.wav").exists()
    before = {path.name: path.read_bytes() for path in out.iterdir()}
    with pytest.raises(FileExistsError):
        audio.stage(out)
    assert before == {path.name: path.read_bytes() for path in out.iterdir()}


@pytest.mark.skipif(os.geteuid() == 0, reason="root bypasses real directory write permissions")
@pytest.mark.parametrize("failure", ["encoder", "timeout"])
@pytest.mark.parametrize("entry", ["api", "cli"])
def test_record_permission_failure_preserves_encoder_error_and_reports_secondary(
        tmp_path, encoder, monkeypatch, capsys, failure, entry):
    out = tmp_path / "record-denied"
    primary = (subprocess.TimeoutExpired("owned-contact-encoder", 20) if failure == "timeout"
               else subprocess.CalledProcessError(7, "owned-contact-encoder"))
    def fail(command, **kwargs):
        Path(command[-1]).write_bytes(b"partial owned candidate")
        out.chmod(0o500)
        raise primary
    monkeypatch.setattr(audio.subprocess, "run", fail)
    try:
        if entry == "api":
            with pytest.raises(subprocess.SubprocessError) as raised:
                audio.stage(out)
            assert raised.value is primary
            details = "\n".join(primary.__notes__)
        else:
            monkeypatch.setattr(sys, "argv", ["stage_contact_audio.py", "--out", str(out)])
            with pytest.raises(SystemExit) as raised:
                audio.main()
            assert raised.value.code == 1
            captured = capsys.readouterr()
            assert not captured.out
            details = captured.err
            assert type(primary).__name__ in details
            assert ("20 seconds" if failure == "timeout" else "exit status 7") in details
        assert "Failed to record candidates: PermissionError" in details
        assert str(out / "recipe.json") in details
        assert not (out / "recipe.json").exists()
        assert (out / "contact_crystal.ogg").read_bytes() == b"partial owned candidate"
    finally:
        if out.exists():
            out.chmod(0o700)


@pytest.mark.skipif(os.geteuid() == 0, reason="root bypasses real directory write permissions")
@pytest.mark.parametrize("entry", ["api", "cli"])
def test_successful_encode_with_unwritable_record_still_fails(
        tmp_path, encoder, monkeypatch, capsys, entry):
    out = tmp_path / "encoded-record-denied"
    encode = audio.subprocess.run
    def encode_then_revoke(command, **kwargs):
        encode(command, **kwargs)
        if Path(command[-1]).name == "contact_biological.ogg":
            out.chmod(0o500)
    monkeypatch.setattr(audio.subprocess, "run", encode_then_revoke)
    try:
        if entry == "api":
            with pytest.raises(PermissionError):
                audio.stage(out)
        else:
            monkeypatch.setattr(sys, "argv", ["stage_contact_audio.py", "--out", str(out)])
            with pytest.raises(SystemExit) as raised:
                audio.main()
            assert raised.value.code == 1
            captured = capsys.readouterr()
            assert not captured.out and "PermissionError" in captured.err
        assert len(encoder) == 3
        assert not (out / "recipe.json").exists()
        assert len(list(out.glob("*.ogg"))) == 3
    finally:
        if out.exists():
            out.chmod(0o700)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="optional actual encoder control")
def test_actual_encoder_repeats_wav_and_ogg_bytes_and_decodes_finite_output(tmp_path):
    one, two = tmp_path / "one", tmp_path / "two"
    audio.stage(one, 42)
    audio.stage(two, 42)
    for profile in audio.PROFILES:
        for suffix in ("wav", "ogg"):
            name = f"contact_{profile}.{suffix}"
            assert (one / name).read_bytes() == (two / name).read_bytes()
        result = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(one / f"contact_{profile}.ogg"),
                                 "-f", "f32le", "pipe:1"], capture_output=True, check=True, timeout=10)
        decoded = np.frombuffer(result.stdout, dtype="<f4")
        assert np.isfinite(decoded).all() and np.any(decoded)
        assert 0.15 <= len(decoded) / audio.RATE <= 0.5
        assert 20 * np.log10(np.max(np.abs(decoded))) <= audio.PEAK_DB
        reconstructed = audio.decoded_samples(one / f"contact_{profile}.ogg", 4)
        assert 20 * np.log10(np.max(np.abs(reconstructed))) <= audio.PEAK_DB


@pytest.mark.parametrize("bad", [np.zeros(9000), np.full(9000, np.nan), np.full(9000, 0.92)])
def test_encoded_failures_are_preserved_without_accepting_unsafe_samples(tmp_path, encoder, monkeypatch, bad):
    monkeypatch.setattr(audio, "decoded_samples", lambda *args: bad)
    out = tmp_path / "unsafe-encoded"
    with pytest.raises(ValueError):
        audio.stage(out, 42)
    record = json.loads((out / "recipe.json").read_text())
    assert record["status"] == "failed"
    assert (out / "contact_crystal.ogg").exists()
    assert not (out / "contact_ore.wav").exists()
    assert not record["clips"]


def test_reconstructed_peak_is_checked_even_when_decoded_samples_pass(tmp_path, encoder, monkeypatch):
    monkeypatch.setattr(audio, "decoded_samples", lambda path, oversample=1:
                        np.full(9000, 0.7 if oversample == 1 else 0.92))
    with pytest.raises(ValueError, match="dBTP"):
        audio.stage(tmp_path / "inter-sample-failure", 42)
