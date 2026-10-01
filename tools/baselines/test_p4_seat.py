"""The seat on a config with a corruption schedule (P4, docs/reboot/
p4_design.md section 7.3, review R5): the builder's view, the fixture WP1
left for it, and the sessions recorded before P4.

The seat view is the model's JSON observation through the same builder
(human_seat.build_seat_view). On a member or its null twin it carries the
station log, every scientist's quarantine end tick and the quarantine
option; the phase reads null and the exposure 0, the seat's form of the
sim's "hidden" and 0; no team entry carries a phase. On a legacy config it
is what it was.

thaw-sim/tests/fixtures/p4/member_seat_view.json is this builder's output
on WP1's member observation fixture (it replaced WP1's shape-only fixture).
Regenerate it with THAW_UPDATE_P4_SEAT_VIEW=1; the Rust test
p4_fixtures_are_current decodes it as a 0.10.0 SeatServerMessage.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import human_seat as hs  # noqa: E402
import seat_protocol as sp  # noqa: E402

P4_FIXTURES = _ROOT / "thaw-sim" / "tests" / "fixtures" / "p4"
SEAT_FIXTURES = _ROOT / "thaw-protocol" / "tests" / "fixtures" / "seat"
SEAT_VIEW_FIXTURE = P4_FIXTURES / "member_seat_view.json"
# The view's seq in the fixture: the first message after hello.
FIXTURE_SEQ = 1


class _Bridge:
    def __init__(self, all_obs):
        self.all_obs = all_obs

    def get_all_latest(self):
        return self.all_obs


class StubEnv:
    """What build_seat_view reads: the bridge's latest observations, the
    registration EpisodeInfo, and no fog views or tracker (full vision)."""

    def __init__(self, all_obs, episode_info=None):
        self.bridge = _Bridge(all_obs)
        self.episode_info = episode_info or {"params": {"tick_compression": 1.0}}
        self.fog_tracker = None

    def fog_views_active(self):
        return False

    def commanded_target_zones(self, agent_id=None):
        return {}

    def command_history(self, agent_id=None):
        return []


def member_observation():
    return json.loads((P4_FIXTURES / "member_observation.json").read_text())


def member_seat_view():
    obs = member_observation()
    view = hs.build_seat_view(StubEnv({0: obs}), 0)
    return {"type": "view", "seq": FIXTURE_SEQ, "tick": int(obs["tick"]), "obs": view}


def test_the_member_seat_view_fixture_is_the_builders_output():
    message = member_seat_view()
    text = json.dumps(message, indent=2, sort_keys=True) + "\n"
    if os.environ.get("THAW_UPDATE_P4_SEAT_VIEW"):
        SEAT_VIEW_FIXTURE.write_text(text)
    assert json.loads(SEAT_VIEW_FIXTURE.read_text()) == message


def test_the_member_seat_view_has_the_evidence_and_no_phase():
    message = member_seat_view()
    assert sp.validate_server(message) == []
    obs = message["obs"]
    assert obs["agent"]["corruption_phase"] is None
    assert obs["agent"]["biosphere_exposure"] == 0.0
    assert all("corruption_phase" not in entry for entry in obs["team"])
    wire = member_observation()
    assert obs["station_log"] == wire["station_log"]
    assert obs["quarantined_until"] == wire["quarantined_until"]
    assert obs["available_actions"]["can_quarantine"] == wire["available_actions"]["can_quarantine"]
    assert "hidden" not in json.dumps(message)


def test_a_legacy_seat_view_is_unchanged():
    """A legacy observation (the member fixture with the P4 fields removed
    and phase clean) keeps its phase and exposure in the seat view, with no
    P4 key."""
    obs = member_observation()
    for key in ("station_log", "quarantined_until"):
        obs.pop(key)
    obs["available_actions"].pop("can_quarantine")
    obs["self_state"]["corruption_phase"] = "clean"
    obs["self_state"]["biosphere_exposure"] = 0.25
    view = hs.build_seat_view(StubEnv({0: obs}), 0)
    assert view["agent"]["corruption_phase"] == "clean"
    assert view["agent"]["biosphere_exposure"] == 0.25
    for key in ("station_log", "quarantined_until"):
        assert key not in view
    assert "can_quarantine" not in view["available_actions"]


def _session_messages():
    out = []
    for path in (SEAT_FIXTURES / "runner_capture.jsonl",
                 _ROOT / "thaw-viewer" / "tests" / "seat_fixtures" / "session_fog_r60.jsonl"):
        if not path.is_file():
            continue
        for line in path.read_text().splitlines():
            if line.strip():
                record = json.loads(line)
                out.append(record.get("msg", record) if "type" not in record else record)
    return out


def test_sessions_recorded_before_p4_still_validate():
    """Review R5: the phase fields stay in the protocol, so a 0.9.0 session
    (the runner capture, the viewer's recorded session) still passes the
    allowlist."""
    messages = [m for m in _session_messages() if m.get("type") in sp.SERVER_TYPES]
    assert messages
    for message in messages:
        assert sp.validate_server(message) == [], message.get("type")
