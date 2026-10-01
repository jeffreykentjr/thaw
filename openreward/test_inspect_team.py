"""Free Inspect task checks against the local simulator."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

import pytest
import toml
from inspect_ai import eval
from inspect_ai.model import ModelOutput, get_model

from openreward import sim_manager
from openreward.inspect_team import _parse_commands, _seat_text_views, _seat_views, thaw_team
from openreward.python_api import Transition


ROOT = Path(__file__).resolve().parents[1]


def _binary_available():
    try:
        sim_manager._find_thaw_sim_binary()
        return True
    except FileNotFoundError:
        return False


def test_team_batch_requires_every_seat_before_dispatch():
    assert _parse_commands('{"0":"Noop","1":"Noop"}', (0, 1)) == {
        0: "Noop", 1: "Noop",
    }
    with pytest.raises(ValueError, match="exactly these seats"):
        _parse_commands('{"0":"Noop"}', (0, 1))
    with pytest.raises(ValueError, match="wire action shape"):
        _parse_commands('{"0":"Noop","1":2}', (0, 1))
    with pytest.raises(ValueError, match="JSON object"):
        _parse_commands("not JSON", (0, 1))


def test_team_view_rejects_cross_seat_tick_mismatch():
    turn = Transition(2, {0: {"tick": 2}, 1: {"tick": 1}}, False, None)
    with pytest.raises(RuntimeError, match="not aligned"):
        _seat_views(turn, (0, 1))
    with pytest.raises(RuntimeError, match="not aligned"):
        _seat_text_views(turn, (0, 1), {})


def test_text_view_uses_each_seat_offer_without_cross_seat_fields():
    def wire(seat, target):
        return {"tick": 2,
                "self_state": {"position": {"x": float(seat), "y": 0.0},
                               "inventory": []},
                "available_actions": {"can_deposit": [{
                    "target_id": target, "target_type": "outpost",
                    "accepts": ["HeatCell"], "depositable_inventory_slots": [seat],
                }]}}

    turn = Transition(2, {0: wire(0, 731), 1: wire(1, 999)}, False, None)
    text = _seat_text_views(turn, (0, 1), {})
    first, second = text.split("=== SCIENTIST 1 ===")
    assert "=== SCIENTIST 0 ===" in first
    assert "target_id=731" in first and "target_id=999" not in first
    assert "target_id=999" in second and "target_id=731" not in second
    with pytest.raises(RuntimeError, match="public episode information"):
        _seat_text_views(turn, (0, 1), None)
    with pytest.raises(ValueError, match="observation_mode"):
        thaw_team(observation_mode="yaml")


@pytest.mark.skipif(not _binary_available(), reason="thaw-sim binary not built")
def test_inspect_task_reaches_real_terminal_result_with_script_and_fake_model(tmp_path):
    source = (ROOT / "episodes" / "fog_r60_1x.toml").read_text()
    assert "max_ticks = 18000" in source
    name = f"zz_test_inspect_{uuid.uuid4().hex}"
    config = ROOT / "episodes" / f"{name}.toml"
    config.write_text(source.replace("max_ticks = 18000", "max_ticks = 4", 1))
    try:
        scripted = eval(
            thaw_team(config=name, seed=9, max_steps=4, scripted_noop=True),
            model="mockllm/model", display="none", log_dir=str(tmp_path),
        )
        fake_model = get_model(
            "mockllm/model", memoize=False,
            custom_outputs=[ModelOutput.from_content(
                model="mockllm/model", content='{"0":"Noop","1":"Noop"}'
            ) for _ in range(3)],
        )
        generated = eval(
            thaw_team(config=name, seed=9, max_steps=4),
            model=fake_model, display="none", log_dir=str(tmp_path),
        )
    finally:
        config.unlink(missing_ok=True)
    for logs in (scripted, generated):
        assert len(logs) == 1 and logs[0].status == "success"
        sample = logs[0].samples[0]
        result = sample.scores["thaw_team_result"].metadata["team_result"]
        assert sample.scores["thaw_team_result"].value == {
            "win": 1.0, "partial": 0.5, "loss": 0.0, "timeout": 0.0,
        }[result["outcome"]]
        assert result["survival_ticks"] == 4
        prompts = [message.content for message in sample.messages if message.role == "user"]
        assert any('"0":' in prompt and '"1":' in prompt for prompt in prompts)
        assert all("global_state" not in prompt for prompt in prompts)
        assert all('"nodes":' not in prompt for prompt in prompts)
        first_views = json.loads(next(prompt.split("\n", 1)[1] for prompt in prompts
                                      if prompt.startswith("Thaw tick 1.")))
        assert all(view["visible_resources"] == [] for view in first_views.values())
    assert (scripted[0].samples[0].scores["thaw_team_result"].metadata ==
            generated[0].samples[0].scores["thaw_team_result"].metadata)


@pytest.mark.skipif(not _binary_available(), reason="thaw-sim binary not built")
def test_inspect_text_mode_live_fog_privacy_and_action_round_trip(tmp_path):
    config = toml.load(ROOT / "episodes" / "fog_r60_1x.toml")
    config["max_ticks"] = 4
    config["params"]["movement_speed"] = 200.0
    path = tmp_path / "inspect_text_fog.toml"
    path.write_text(toml.dumps(config))
    first_action = json.dumps({"0": {"Move": {"target": {"x": -120.0, "y": 60.0}}},
                               "1": "Noop"})
    fake_model = get_model(
        "mockllm/model", memoize=False,
        custom_outputs=[ModelOutput.from_content(
            model="mockllm/model", content=action,
        ) for action in (first_action, '{"0":"Noop","1":"Noop"}',
                         '{"0":"Noop","1":"Noop"}')],
    )
    logs = eval(
        thaw_team(config=str(path), seed=7, max_steps=4,
                  observation_mode="text"),
        model=fake_model, display="none", log_dir=str(tmp_path),
    )
    assert len(logs) == 1 and logs[0].status == "success"
    sample = logs[0].samples[0]
    result = sample.scores["thaw_team_result"].metadata["team_result"]
    assert result["survival_ticks"] == 4
    prompts = [message.content for message in sample.messages if message.role == "user"]
    tick2 = next(prompt for prompt in prompts if prompt.startswith("Thaw tick 2."))
    seat0, seat1 = tick2.split("=== SCIENTIST 1 ===")
    assert "Last Action: move ->" in seat0
    assert "gather:" in seat0 and "gather:" not in seat1
    assert "global_state" not in tick2 and '"visible_resources"' not in tick2
