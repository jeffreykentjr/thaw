"""Free K2/K3/K1 authoring-template walkthrough."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.sim_manager import _find_thaw_sim_binary  # noqa: E402
from tools import author_mechanic as author  # noqa: E402

EXAMPLE = ROOT / "templates/mechanic/resource_plague.example.json"
BROKEN = ROOT / "templates/mechanic/broken_event.example.json"
SHEDDING = ROOT / "templates/mechanic/vein_shedding.example.json"


def _binary() -> Path:
    try:
        return Path(_find_thaw_sim_binary())
    except FileNotFoundError:
        pytest.skip("no thaw-sim binary; run cargo build")


def test_template_rechecks_compiled_links_and_archived_card():
    report = author.validate(EXAMPLE, _binary(), archived_only=True)
    assert report["status"] == "validated"
    assert report["mechanic_id"] == "resource_plague"
    assert report["k2_declaration"] == "checked_by_binary"
    assert report["k3_registry"]["events"] == ["plague"]
    assert report["k1_certification"]["gates"]["construction"] == "pass"
    assert report["k1_certification"]["witness"]["status"] == "not_run"
    assert report["k1_certification"]["benchmark_admitted"] is False
    assert report["access_enforcement"] is False
    assert all(len(value) == 64 for value in report["sources"].values())


def test_eventless_mechanic_checks_compiled_declaration_without_claiming_certification():
    report = author.validate(SHEDDING, _binary(), archived_only=True)
    assert report["mechanic_id"] == "vein_shedding"
    assert report["event_id"] is None
    assert report["condition_id"] is None
    assert report["k1_certification"] == {
        "status": "not_provided", "mechanic_certified": False,
        "benchmark_admitted": False,
    }
    assert "card_sha256" not in report["sources"]


def test_eventless_descriptor_rejects_an_uncompiled_mechanic(tmp_path):
    data = json.loads(SHEDDING.read_text())
    data["mechanic_id"] = "missing_mechanic"
    path = tmp_path / "missing.json"
    path.write_text(json.dumps(data))
    with pytest.raises(author.AuthoringError, match="no compiled K2 declaration"):
        author.validate(path, _binary(), archived_only=True)


def test_broken_event_fixture_fails_with_a_named_link(capsys):
    assert author.main(["--descriptor", str(BROKEN), "--sim-binary", str(_binary()),
                        "--archived-only"]) == 1
    failed = json.loads(capsys.readouterr().out)
    assert failed["status"] == "failed"
    assert "missing_event" in failed["error"]
    assert "content event" in failed["error"]


def test_template_placeholders_and_unknown_fields_fail_clearly(tmp_path):
    template = ROOT / "templates/mechanic/descriptor.template.json"
    data = author.load_descriptor(template)
    assert data["mechanic_id"] == "replace_with_declared_mechanic_id"
    data["extra"] = True
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(data))
    with pytest.raises(author.AuthoringError, match="exactly"):
        author.load_descriptor(bad)
    data.pop("extra")
    data["schema_version"] = 2
    bad.write_text(json.dumps(data))
    with pytest.raises(author.AuthoringError, match="schema_version"):
        author.load_descriptor(bad)
    data["schema_version"] = True
    bad.write_text(json.dumps(data))
    with pytest.raises(author.AuthoringError, match="schema_version"):
        author.load_descriptor(bad)
