"""A generated science mission is reported verified only after real play wins."""

from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openreward.sim_manager import _find_thaw_sim_binary  # noqa: E402
from tools import verify_generated_research as verification  # noqa: E402


@pytest.mark.parametrize(
    ("profile", "seed"), [("train", 1), ("public-heldout-dev", 42)])
@pytest.mark.local_validation
def test_playability_check_requires_repeatable_win_and_passive_control(profile, seed):
    try:
        binary = _find_thaw_sim_binary()
    except FileNotFoundError:
        pytest.skip("build a matching thaw-sim binary first")

    report = verification.verify(seed, binary, profile)

    assert report["status"] == "physically_verified", report["failures"]
    assert report["win"] is True
    assert report["same_seed_repeat_matches"] is True
    assert report["terminal_tick"] == 3000
    assert report["research_result"]["met"] is True
    assert report["no_action_control"]["outcome"] == "partial"
    assert report["no_action_control"]["research_result"]["met"] is False
    assert report["actions"]
    assert all("arguments" in action for action in report["actions"])


def test_terminal_partial_is_never_reported_as_physically_verified(monkeypatch, tmp_path):
    binary = tmp_path / "sim"
    binary.write_text("placeholder")
    binary.chmod(0o755)

    def play_partial(seed, *, passive, config):
        return {
            "seed": seed,
            "control": "passive" if passive else "policy",
            "tick": 3000,
            "outcome": "partial",
            "total_energy_spent": 0.0,
            "goal_tick": None,
            "goal_tick_window": None,
            "goal_node_count": 2,
            "goal_nodes": ["r1_0", "r1_1"],
            "goal_mode": "all",
            "research": {"met": False, "detail": "committed 0 of 1 nodes"},
            "unlocked": ["survey"],
            "tree_sha256": "same-tree",
            "episode_sha256": "same-episode",
            "steps": 15,
            "wall_seconds": 0.0,
            "deposit_plan": [],
            "batches": [],
            "actions": [],
        }

    monkeypatch.setattr(verification, "play", play_partial)
    report = verification.verify(1, binary, "train")

    assert report["status"] == "not_verified"
    assert report["win"] is False
    assert any("reference did not win the simulator research goal" in failure
               for failure in report["failures"])


def test_public_heldout_verification_only_accepts_named_smoke_seeds(tmp_path):
    binary = tmp_path / "fake-sim"
    binary.write_text("sim placeholder")
    binary.chmod(0o755)
    with pytest.raises(ValueError, match="only listed smoke seeds"):
        verification.verify(6, binary, "public-heldout-dev")
