"""HS-6: the replay check (tools/seat/replay_session.py,
docs/reboot/human_seat_design.md section 6.7).

The pure tests read synthetic rows: the landing tick of each kind of row and
its consistency checks, which rows count as landed commands, the RESULT_JSON
readers and the refusals. The sim tests run llm_agent in process with the
fake provider (USD 0) and replay what they wrote:

- a seat-bot session (the human seat on assigned16 with messaging), whose
  runner records a final snapshot by default;
- a per-agent model run beside a scripted seat, and a centralized run;
- a replay-clock session with a slow seat, where charges move the landing
  ticks, as the check that a row's tick_before is its landing tick there
  too;
- an episode that ends on its own, checked on the sim's score;
- negative controls: a command moved by one tick, a changed argument and a
  wrong recorded hash each fail the check;
- a recorded paid trace, when one is present locally (rebuttal/runs or
  THAW_REPLAY_RUNS_DIR); skipped otherwise.
"""

from __future__ import annotations

import contextlib
import copy
import gzip
import hashlib
import io
import json
import os
import sys
import uuid
from pathlib import Path
from unittest import mock

import msgpack
import pytest
import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_ROOT / "tools" / "baselines"))
sys.path.insert(0, str(_ROOT))
sys.path.insert(0, str(_HERE))

import llm_agent  # noqa: E402
from tools.seat import replay_session as rs  # noqa: E402
from tools.seat import replay_timeline as rt  # noqa: E402
from tools.seat import offline_capture as oc  # noqa: E402
from tools.seat import counterfactual_pair as cp  # noqa: E402
from tools.seat import counterfactual_api as ca  # noqa: E402
from tools.seat import source_catalog as sc  # noqa: E402
from tools.seat import replay_views as rv  # noqa: E402
from tools.seat import null_frame_gate as nf  # noqa: E402
from tools.engine.witness import canonical_snapshot  # noqa: E402


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout",
)


# --------------------------------------------------------------------------- #
# Pure tests
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("output_finished,advanced", [
    (False, 1), (True, 1), (True, 0), (False, 0)])
def test_replayer_captures_terminal_tick_once_when_score_arrives_first(
        output_finished, advanced):
    from types import SimpleNamespace

    class Bridge:
        episode_finished = False
        terminal_data = None
        requests = 0
        seat_ready = False

        def wait_for_observations_at_tick(self, tick, seats, timeout):
            assert tick == 24 and list(seats) == [0, 1]
            self.seat_ready = True

        def request_snapshot(self):
            self.requests += 1
            return {"status": "ok", "tick": 24, "snapshot": b"terminal-world"}

    class Environment:
        def __init__(self):
            self.bridge = Bridge()

        def _check_finished(self):
            return self.bridge.episode_finished

        def advance_ticks(self, _params):
            self.bridge.episode_finished = True
            self.bridge.terminal_data = {"survival_ticks": 24, "outcome": "win"}
            metadata = {"tick_after": 23 + advanced, "advanced_ticks": advanced}
            if output_finished:
                metadata.update({"survival_ticks": 24, "outcome": "win"})
            return SimpleNamespace(
                metadata=metadata, finished=output_finished)

    captured = []
    replayer = rs.Replayer.__new__(rs.Replayer)
    replayer.env = Environment()
    replayer.agent_count = 2
    replayer.tick = 23
    def capture(tick, snapshot):
        assert replayer.env.bridge.seat_ready
        captured.append((tick, snapshot))
    replayer.on_tick = capture
    replayer.last_recorded_tick = None

    assert not replayer.advance_to(24)
    replayer.record_tick()
    assert captured == [(24, b"terminal-world")]
    assert replayer.env.bridge.requests == 1


def test_replayer_does_not_snapshot_a_terminal_notice_without_a_new_tick():
    from types import SimpleNamespace

    class Environment:
        def __init__(self):
            self.bridge = SimpleNamespace(
                episode_finished=False, terminal_data={"survival_ticks": 24})

        def _check_finished(self):
            return self.bridge.episode_finished

        def advance_ticks(self, _params):
            self.bridge.episode_finished = True
            return SimpleNamespace(
                metadata={"tick_after": 23, "advanced_ticks": 0}, finished=True)

    replayer = rs.Replayer.__new__(rs.Replayer)
    replayer.env = Environment()
    replayer.tick = 23
    replayer.on_tick = lambda *_: pytest.fail("terminal notice is not a new tick")
    replayer.last_recorded_tick = 23
    assert not replayer.advance_to(24)


def test_replayer_refuses_a_missing_terminal_seat_view():
    from types import SimpleNamespace
    from openreward.zmq_bridge import ObservationWaitTimeout

    class Bridge:
        def wait_for_observations_at_tick(self, tick, seats, timeout):
            assert tick == 24 and list(seats) == [0, 1] and timeout == 0.01
            raise ObservationWaitTimeout("scientist 1 did not reach tick 24")

    replayer = rs.Replayer.__new__(rs.Replayer)
    replayer.env = SimpleNamespace(bridge=Bridge())
    replayer.agent_count = 2
    with pytest.raises(rs.NotReplayable, match="scientist 1 did not reach tick 24"):
        replayer.await_tick(24, timeout=0.01)


@pytest.mark.parametrize("outcome", ["win", "loss", "partial", "timeout"])
@pytest.mark.parametrize("advanced", [0, 1])
def test_terminal_score_replay_does_not_require_unreferenced_pub_views(outcome, advanced):
    from types import SimpleNamespace
    class Environment:
        def __init__(self):
            self.bridge = SimpleNamespace(episode_finished=False, terminal_data=None)
        def _check_finished(self):
            return self.bridge.episode_finished
        def advance_ticks(self, _params):
            self.bridge.episode_finished = True
            self.bridge.terminal_data = {"outcome":outcome,"survival_ticks":24}
            return SimpleNamespace(finished=True,metadata={"advanced_ticks":advanced,"tick_after":23+advanced})
    replayer = rs.Replayer.__new__(rs.Replayer)
    replayer.env = Environment(); replayer.tick = 23
    replayer.on_tick = None; replayer.last_recorded_tick = None
    replayer.await_tick = lambda *_: pytest.fail("terminal score replay does not compare PUB views")
    assert not replayer.advance_to(24)
    assert replayer.tick == 24


@pytest.mark.parametrize("outcome,on_tick", [("infrastructure_error",None),("win",lambda *_:None)])
def test_terminal_replay_keeps_required_view_checks(outcome,on_tick):
    from types import SimpleNamespace
    class Environment:
        def __init__(self):
            self.bridge = SimpleNamespace(episode_finished=False,terminal_data=None)
        def _check_finished(self):
            return self.bridge.episode_finished
        def advance_ticks(self,_params):
            self.bridge.episode_finished = True
            self.bridge.terminal_data = {"outcome":outcome,"survival_ticks":24}
            return SimpleNamespace(finished=True,metadata={"advanced_ticks":1,"tick_after":24})
    replayer = rs.Replayer.__new__(rs.Replayer)
    replayer.env = Environment(); replayer.tick = 23
    replayer.on_tick = on_tick; replayer.last_recorded_tick = None
    def missing(_tick):
        raise rs.NotReplayable("required seat views unavailable")
    replayer.await_tick = missing
    with pytest.raises(rs.NotReplayable,match="required seat views"):
        replayer.advance_to(24)


@pytest.mark.parametrize("outcome", ["win","loss","partial","timeout"])
def test_control_score_resolves_terminal_chunk_before_pub_flag(outcome):
    from types import SimpleNamespace
    class Environment:
        def __init__(self):
            self.bridge = SimpleNamespace(episode_finished=False,terminal_data=None,
                request_final_score=lambda:{"outcome":outcome,"survival_ticks":24})
        def _check_finished(self):
            return self.bridge.episode_finished
        def advance_ticks(self,_params):
            return SimpleNamespace(finished=False,metadata={"advanced_ticks":1000,"tick_after":1023})
    replayer = rs.Replayer.__new__(rs.Replayer)
    replayer.env = Environment(); replayer.tick = 23
    replayer.on_tick = None; replayer.last_recorded_tick = None
    replayer.await_tick = lambda *_:pytest.fail("physical terminal tail is not a PUB target")
    assert not replayer.advance_to(1023)
    assert replayer.tick == 24
    assert replayer.terminal() == {"outcome":outcome,"survival_ticks":24}


@pytest.mark.parametrize("score", [None,{"status":"pending"},{"outcome":"infrastructure_error","survival_ticks":24},
    {"outcome":"win","survival_ticks":True},{"outcome":"win","survival_ticks":-1}])
def test_missing_views_cannot_be_recovered_with_invalid_control_score(score):
    from types import SimpleNamespace
    class Environment:
        def __init__(self):
            self.bridge = SimpleNamespace(episode_finished=False,terminal_data=None,request_final_score=lambda:score)
        def _check_finished(self):
            return self.bridge.episode_finished
        def advance_ticks(self,_params):
            return SimpleNamespace(finished=False,metadata={"advanced_ticks":1,"tick_after":24})
    replayer = rs.Replayer.__new__(rs.Replayer)
    replayer.env = Environment(); replayer.tick = 23
    replayer.on_tick = None; replayer.last_recorded_tick = None
    def missing(_tick):
        raise rs.NotReplayable("nonterminal seat views missing")
    replayer.await_tick = missing
    with pytest.raises(rs.NotReplayable,match="nonterminal seat views"):
        replayer.advance_to(24)


@pytest.mark.parametrize("late,capture",[(False,False),(True,False),(False,True)])
def test_final_command_batch_keeps_terminal_score_and_view_references(late,capture,monkeypatch):
    from types import SimpleNamespace
    scores=iter([None,{"outcome":"loss","survival_ticks":24}] if late else [{"outcome":"loss","survival_ticks":24}])
    def request():
        assert not capture
        return next(scores)
    env=SimpleNamespace(bridge=SimpleNamespace(request_final_score=request),_dispatch_batch=None)
    def begin():env._dispatch_batch=[]
    def commit():
        env._dispatch_batch=None
        return [SimpleNamespace(metadata={"outcome":"loss","survival_ticks":24},finished=True)]
    env.begin_dispatch_batch=begin;env.commit_dispatch_batch=commit
    env.abort_dispatch_batch=lambda:None
    monkeypatch.setattr(llm_agent,"dispatch_tool_call",lambda *a:(SimpleNamespace(metadata={"deferred_dispatch":True}),None))
    replayer=rs.Replayer.__new__(rs.Replayer);replayer.env=env;replayer.tick=23
    replayer.on_tick=(lambda *_:None) if capture else None
    seen=[]
    def await_tick(tick):
        seen.append(tick)
        if late:raise rs.NotReplayable("terminal PUB delayed")
    replayer.await_tick=await_tick;replayer.record_tick=lambda:None
    command=rs.Command(23,0,0,"move_to",{"agent_id":0,"target_zone":1},"finished",24,1)
    [(_command,output,refused)]=replayer.land([command])
    assert replayer.tick == 24 and output.finished and refused is None
    assert seen == ([24] if late or capture else [])


@pytest.mark.parametrize("outcome", ["win", "loss", "partial", "timeout"])
def test_terminal_tool_result_binds_missing_action_tick_to_scored_tick(outcome):
    from types import SimpleNamespace
    output = SimpleNamespace(finished=True, metadata={"outcome": outcome, "survival_ticks": 24})
    assert rs.tool_result_reference(output) == ("finished", 24)
    output.metadata.update(action_result="accepted", tick_after=25)
    assert rs.tool_result_reference(output) == ("accepted", 25)


@pytest.mark.parametrize("finished,outcome,tick", [
    (False, "win", 24), (True, "infrastructure_error", 24),
    (True, "win", True), (True, "win", -1), (True, "win", None),
])
def test_tool_result_does_not_invent_a_terminal_reference(finished, outcome, tick):
    from types import SimpleNamespace
    output = SimpleNamespace(finished=finished, metadata={"outcome": outcome, "survival_ticks": tick})
    assert rs.tool_result_reference(output) == (None, None)


@pytest.mark.parametrize("change", [None, "result", "tool", "type", "before", "after",
                                  "score_tick", "score_outcome", "end", "expected_tick",
                                  "expected_result", "finished"])
def test_terminal_pending_move_projection_requires_exact_final_command(change):
    from dataclasses import replace
    from types import SimpleNamespace
    command = rs.Command(23, 0, 0, "move_to", {"agent_id": 0, "target_zone": 1}, "finished", 24, 1)
    output = SimpleNamespace(finished=False, metadata={"action_result": "pending", "action_type": "move",
                             "tick_before": 23, "tick_after": 24})
    score = {"outcome": "loss", "survival_ticks": 24}
    end_tick = 24
    if change == "result": output.metadata["action_result"] = "failed_precondition"
    if change == "tool": command = replace(command, name="gather")
    if change == "type": output.metadata["action_type"] = "gather"
    if change == "before": output.metadata["tick_before"] = 22
    if change == "after": output.metadata["tick_after"] = 25
    if change == "score_tick": score["survival_ticks"] = 25
    if change == "score_outcome": score["outcome"] = "infrastructure_error"
    if change == "end": end_tick = 25
    if change == "expected_tick": command = replace(command, tick_after=25)
    if change == "expected_result": command = replace(command, action_result="success")
    if change == "finished": output.finished = True
    assert rs.terminal_pending_move_reply(command, output, score, end_tick) is (change is None)



@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("change", [None, "failed", "not_terminal", "tool", "after", "before",
    "score_tick", "score_outcome", "source_score", "source_dispatch", "source_metadata",
    "source_args", "source_tick", "source_seat", "source_receipt_tick", "source_target",
    "source_detail", "source_slot", "snapshot_status", "snapshot_tick", "world_tick",
    "snapshot_seat", "duplicate_seat", "snapshot_result", "snapshot_target", "snapshot_detail",
    "snapshot_timestamp", "snapshot_location", "snapshot_slot", "missing_snapshot",
    "wrapper_type", "wrapper_before", "wrapper_seat"])
def test_terminal_deposit_projection_requires_matching_current_receipts(reverse, change):
    from dataclasses import replace
    from types import SimpleNamespace

    receipt = dict(action_submitted=dict(action_type="deposit", target=0),
                   action_executed=dict(action_type="deposit", target=0),
                   result="success", detail="deposited 2 FilterCompound", outcome_tick=24)
    normal = dict(action_result="success", action_type="deposit", acting_agent_id=0,
                  tick_before=23, tick_after=24)
    terminal = dict(outcome="win", survival_ticks=24, action_result="finished")
    recorded = dict(normal, **{k: v for k, v in terminal.items()}) if reverse else dict(normal)
    command = rs.Command(23, 0, 0, "deposit", dict(agent_id=0, slot=0, target=0),
                         "finished" if reverse else "success", 24, 1)
    output = SimpleNamespace(finished=not reverse, metadata=dict(normal) if reverse else dict(terminal))
    public = dict(tick=24, agent=dict(id=0, last_action_outcome=copy.deepcopy(receipt),
                  inventory=[dict(slot=0, item=None, quantity=0)]))
    row = dict(dispatched=True, action_name="deposit", action_result=command.action_result,
               agent_id=0, tool_metadata=recorded, tool_args_json='{"slot":0,"target":0}')
    actor = dict(agent_id=0, action_outcome=dict(receipt, result="Success"),
                 action_timestamp=24, location={"InZone":0}, inventory=dict(slots=[None]))
    world = dict(tick=24, entities=dict(agents=[dict(components=actor)], acting_agents=[]))
    score = dict(outcome="win", survival_ticks=24)
    snapshot = dict(status="ok", tick=24)
    if change == "failed": output.metadata["action_result"] = "failed_precondition"
    if change == "not_terminal": output.finished = reverse
    if change == "tool": command = replace(command, name="gather")
    if change == "after": command = replace(command, tick_after=25)
    if change == "before": command = replace(command, tick=22)
    if change == "score_tick": score["survival_ticks"] = 25
    if change == "score_outcome": score["outcome"] = "infrastructure_error"
    if change == "source_score":
        (recorded if reverse else output.metadata)["survival_ticks"] = 25
    if change == "wrapper_type": output.metadata["action_type"] = "gather"
    if change == "wrapper_before": output.metadata["tick_before"] = 22
    if change == "wrapper_seat": output.metadata["acting_agent_id"] = 1
    if change == "source_dispatch": row["dispatched"] = False
    if change == "source_metadata": recorded["action_result"] = "failed_precondition"
    if change == "source_args": row["tool_args_json"] = '{"slot":1,"target":0}'
    if change == "source_tick": public["tick"] = 23
    if change == "source_seat": public["agent"]["id"] = 1
    if change == "source_receipt_tick": public["agent"]["last_action_outcome"]["outcome_tick"] = 23
    if change == "source_target": public["agent"]["last_action_outcome"]["action_submitted"]["target"] = 1
    if change == "source_detail": public["agent"]["last_action_outcome"]["detail"] = "deposited 3 HeatCell"
    if change == "source_slot": public["agent"]["inventory"][0]["item"] = "FilterCompound"
    if change == "snapshot_status": snapshot["status"] = "error"
    if change == "snapshot_tick": snapshot["tick"] = 23
    if change == "world_tick": world["tick"] = 23
    if change == "snapshot_seat": actor["agent_id"] = 1
    if change == "duplicate_seat": world["entities"]["agents"].append(dict(components=copy.deepcopy(actor)))
    if change == "snapshot_result": actor["action_outcome"]["result"] = "FailedPrecondition"
    if change == "snapshot_target": actor["action_outcome"]["action_executed"] = dict(action_type="deposit",target=1)
    if change == "snapshot_detail": actor["action_outcome"]["detail"] = "deposited 3 HeatCell"
    if change == "snapshot_timestamp": actor["action_timestamp"] = 23
    if change == "snapshot_location": actor["location"] = {"InZone":1}
    if change == "snapshot_slot": actor["inventory"]["slots"][0] = {"item_type":"FilterCompound"}
    row["tool_result_content"] = json.dumps(public)
    snapshot["snapshot"] = msgpack.packb(world, use_bin_type=True)
    if change == "missing_snapshot": snapshot.pop("snapshot")
    proof = rs.terminal_deposit_reply(command, output, score, 24, row, snapshot)
    assert bool(proof) is (change is None)
    if proof:
        assert proof["receipt"] == receipt and proof["basis"] == "terminal_deposit_receipt"

@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("change", [None, "failed", "not_terminal", "tool", "after", "before",
    "score_tick", "score_outcome", "source_score", "source_dispatch", "source_metadata",
    "source_args", "source_tick", "source_seat", "source_receipt_tick", "source_target",
    "source_detail", "source_slot", "source_quantity", "snapshot_status", "snapshot_tick", "world_tick",
    "snapshot_seat", "duplicate_seat", "snapshot_result", "snapshot_target", "snapshot_detail",
    "snapshot_timestamp", "snapshot_slot", "missing_snapshot", "wrapper_type", "wrapper_before",
    "wrapper_seat", "no_ongoing", "ongoing_action", "ongoing_started", "ongoing_remaining",
    "ongoing_remaining_bool", "buffer_slot", "buffer_station", "buffer_material", "buffer_recipe",
    "ongoing_material", "ongoing_recipe", "unknown_arg", "bool_slot", "negative_station"])
def test_terminal_process_projection_requires_exact_started_action(reverse, change):
    from dataclasses import replace
    from types import SimpleNamespace

    summary = dict(action_type="process", target=0)
    receipt = dict(action_submitted=copy.deepcopy(summary), action_executed=copy.deepcopy(summary),
                   result="started", detail="started, ticks_remaining=30", outcome_tick=24)
    normal = dict(action_result="started", action_type="process", acting_agent_id=0,
                  tick_before=23, tick_after=24)
    terminal = dict(outcome="win", survival_ticks=24, action_result="finished")
    recorded = dict(normal, **terminal) if reverse else dict(normal)
    command = rs.Command(23, 0, 0, "process", dict(agent_id=0, input_slot=0, station=0),
                         "finished" if reverse else "started", 24, 1)
    output = SimpleNamespace(finished=not reverse, metadata=dict(normal) if reverse else dict(terminal))
    public = dict(tick=24, agent=dict(id=0, last_action_outcome=copy.deepcopy(receipt),
                  inventory=[dict(slot=0, item="CryoCrystal", quantity=5)]))
    row = dict(dispatched=True, action_name="process", action_result=command.action_result,
               agent_id=0, tool_metadata=recorded, tool_args_json='{"input_slot":0,"station":0}')
    process = dict(input_slot=0, station=0, building_material=False)
    actor = dict(agent_id=0, action_outcome=dict(receipt, result="Started"), action_timestamp=24,
                 action_buffer=dict(Process=copy.deepcopy(process)),
                 inventory=dict(slots=[dict(item_type="CryoCrystal",quantity=5)]))
    ongoing = dict(action=dict(Process=copy.deepcopy(process)), started_tick=24, ticks_remaining=30)
    world = dict(tick=24, entities=dict(agents=[], acting_agents=[dict(components=[actor,ongoing])]))
    score = dict(outcome="win", survival_ticks=24)
    snapshot = dict(status="ok", tick=24)
    if change == "failed": output.metadata["action_result"] = "failed_precondition"
    if change == "not_terminal": output.finished = reverse
    if change == "tool": command = replace(command, name="gather")
    if change == "after": command = replace(command, tick_after=25)
    if change == "before": command = replace(command, tick=22)
    if change == "score_tick": score["survival_ticks"] = 25
    if change == "score_outcome": score["outcome"] = "infrastructure_error"
    if change == "source_score": (recorded if reverse else output.metadata)["survival_ticks"] = 25
    if change == "wrapper_type": output.metadata["action_type"] = "gather"
    if change == "wrapper_before": output.metadata["tick_before"] = 22
    if change == "wrapper_seat": output.metadata["acting_agent_id"] = 1
    if change == "source_dispatch": row["dispatched"] = False
    if change == "source_metadata": recorded["action_result"] = "failed_precondition"
    if change == "source_args": row["tool_args_json"] = '{"input_slot":1,"station":0}'
    if change == "source_tick": public["tick"] = 23
    if change == "source_seat": public["agent"]["id"] = 1
    if change == "source_receipt_tick": public["agent"]["last_action_outcome"]["outcome_tick"] = 23
    if change == "source_target": public["agent"]["last_action_outcome"]["action_submitted"]["target"] = 1
    if change == "source_detail": public["agent"]["last_action_outcome"]["detail"] = "started, ticks_remaining=29"
    if change == "source_slot": public["agent"]["inventory"][0]["item"] = "Ore"
    if change == "source_quantity": public["agent"]["inventory"][0]["quantity"] = 4
    if change == "snapshot_status": snapshot["status"] = "error"
    if change == "snapshot_tick": snapshot["tick"] = 23
    if change == "world_tick": world["tick"] = 23
    if change == "snapshot_seat": actor["agent_id"] = 1
    if change == "duplicate_seat": world["entities"]["agents"].append(dict(components=copy.deepcopy(actor)))
    if change == "snapshot_result": actor["action_outcome"]["result"] = "FailedPrecondition"
    if change == "snapshot_target": actor["action_outcome"]["action_executed"] = dict(action_type="process",target=1)
    if change == "snapshot_detail": actor["action_outcome"]["detail"] = "started, ticks_remaining=29"
    if change == "snapshot_timestamp": actor["action_timestamp"] = 23
    if change == "snapshot_slot": actor["inventory"]["slots"][0] = None
    if change == "no_ongoing": world["entities"]["agents"] = [dict(components=actor)]; world["entities"]["acting_agents"] = []
    if change == "ongoing_action": ongoing["action"] = {"Gather": {"resource_node": 1}}
    if change == "ongoing_started": ongoing["started_tick"] = 23
    if change == "ongoing_remaining": ongoing["ticks_remaining"] = 0
    if change == "ongoing_remaining_bool": ongoing["ticks_remaining"] = True
    if change == "buffer_slot": actor["action_buffer"]["Process"]["input_slot"] = 1
    if change == "buffer_station": actor["action_buffer"]["Process"]["station"] = 1
    if change == "buffer_material": actor["action_buffer"]["Process"]["building_material"] = True
    if change == "buffer_recipe": actor["action_buffer"]["Process"]["recipe_id"] = "other_recipe"
    if change == "ongoing_material": ongoing["action"]["Process"]["building_material"] = True
    if change == "ongoing_recipe": ongoing["action"]["Process"]["recipe_id"] = "other_recipe"
    if change == "unknown_arg": command.args["unknown"] = 1; row["tool_args_json"] = json.dumps(command.args)
    if change == "bool_slot": command.args["input_slot"] = False; row["tool_args_json"] = json.dumps(command.args)
    if change == "negative_station": command.args["station"] = -1; row["tool_args_json"] = json.dumps(command.args)
    row["tool_result_content"] = json.dumps(public)
    snapshot["snapshot"] = msgpack.packb(world, use_bin_type=True)
    if change == "missing_snapshot": snapshot.pop("snapshot")
    proof = rs.terminal_process_reply(command, output, score, 24, row, snapshot)
    assert bool(proof) is (change is None)
    if proof:
        assert proof["receipt"] == receipt and proof["basis"] == "terminal_process_receipt"
        assert proof["process"] == process and proof["ticks_remaining"] == 30


def test_terminal_seat_projection_ignores_only_transport_republish_count():
    source = {"tick": 24, "resources": {"episode_outcome": {
        "republishes": 1, "published": True, "score": {"outcome": "win"}}},
        "entities": {"routes": [{"route_id": 3, "traversable": True}]}}
    projected = copy.deepcopy(source)
    projected["resources"]["episode_outcome"]["republishes"] = 0
    def encode(value):
        return msgpack.packb(value, use_bin_type=True)
    assert rt.terminal_republish_only(encode(source), encode(projected), 24)
    projected["entities"]["routes"][0]["traversable"] = False
    assert not rt.terminal_republish_only(encode(source), encode(projected), 24)
    projected["entities"]["routes"][0]["traversable"] = True
    assert not rt.terminal_republish_only(encode(source), encode(projected), 23)
    projected["resources"]["episode_outcome"]["republishes"] = 2
    assert not rt.terminal_republish_only(encode(source), encode(projected), 24)


def test_source_replay_terminal_transport_exception_is_explicit(tmp_path, monkeypatch):
    from types import SimpleNamespace

    raw = [msgpack.packb({"tick": 24, "resources": {"episode_outcome": {
        "score": {"outcome": "win"}, "published": True, "republishes": count}}},
        use_bin_type=True) for count in (0, 1)]
    calls = 0

    def run(_session, _binary, *, capture_ticks, snapshot_dir):
        nonlocal calls
        data = raw[calls % 2]
        calls += 1
        if snapshot_dir is not None and 24 in capture_ticks:
            snapshot_dir.mkdir(parents=True, exist_ok=True)
            (snapshot_dir / "tick_00000024.msgpack").write_bytes(data)
        row = {"tick": 24, "canonical_sha256": hashlib.sha256(
            canonical_snapshot(data)).hexdigest(),
            "raw_sha256": hashlib.sha256(data).hexdigest()}
        return {"passed": True, "end": {"kind": "terminal", "tick": 24}}, \
            [row], set(capture_ticks), []

    monkeypatch.setattr(rt, "check_eligible", lambda *_: None)
    monkeypatch.setattr(rt, "source_manifest", lambda *_: None)
    monkeypatch.setattr(rt, "read_source_manifest", lambda *_: {})
    monkeypatch.setattr(rt, "source_provenance", lambda *_: {})
    monkeypatch.setattr(rt, "_timeline_run", run)
    session = SimpleNamespace(trace=tmp_path / "trace", header={
        "condition_id": "fixture", "seed": 1})
    binary = tmp_path / "sim"
    strict = rt.reproduce(session, sim_binary=binary, source_sim_sha256="unused",
                          source_runner_commit="fixture", capture_ticks={24},
                          snapshot_dir=tmp_path / "strict")
    assert not strict["passed"] and not strict["terminal_transport_difference"]
    allowed = rt.reproduce(session, sim_binary=binary, source_sim_sha256="unused",
                           source_runner_commit="fixture", capture_ticks={24},
                           snapshot_dir=tmp_path / "allowed",
                           allow_terminal_republish=True)
    assert allowed["passed"] and allowed["terminal_transport_difference"]
    assert not allowed["raw_snapshot_hashes_equal"]


def test_p6_source_catalog_separates_indexed_paths_from_replay_sources(tmp_path):
    root = tmp_path / "runs"
    batch = root / "reboot_p3_fixture" / "cell"
    batch.mkdir(parents=True)
    condition = "fixture_condition"
    binary = tmp_path / "original-sim"
    binary.write_bytes(b"fixture executable")
    binary.chmod(0o755)
    original_manifest = json.dumps(
        {"batch_id": batch.name, "conditions": [condition],
         "git": {"commit": "fixture-commit"},
         "runtime": {"simulator_sha256": sc.sha256(binary)}})
    (batch / "manifest.json").write_text(original_manifest)
    cell = batch / condition
    (cell / "traces").mkdir(parents=True)
    (cell / "logs").mkdir()
    header = {"record_type": "episode_header", "config": "fog_r60_1x",
              "config_sha256": rs._config_sha256("fog_r60_1x"), "seed": 7,
              "trace_schema_version": 2, "clock_mode": "paused",
              "condition_id": condition, "run_id": f"{batch.name}/{condition}/seed-7"}
    trace = cell / "traces" / "ok_s7.jsonl"
    trace.write_text(json.dumps(header) + "\n" + json.dumps(
        {"record_type": "step", "action_name": "terminal_state"}) + "\n")
    log = cell / "logs" / "ok_s7.log"
    log.write_text('RESULT_JSON: {"mode":"complete"}\n')
    missing = f"{condition}/traces/absent_s8.jsonl"
    entries = [(sc.sha256(batch / "manifest.json"), "manifest.json"),
               (sc.sha256(trace), f"{condition}/traces/{trace.name}"),
               (sc.sha256(log), f"{condition}/logs/{log.name}"),
               ("0" * 64, missing)]
    (batch / "SHA256SUMS").write_text("".join(f"{digest}  {path}\n" for digest, path in entries))
    report = sc.catalog(root)
    assert report["totals"] == {"indexed_trace_paths": 2, "local_trace_files": 1,
                                 "verified_trace_files": 1, "replay_source_eligible": 0,
                                 "blocked_candidates": 2}
    by_trace = {row["trace"]: row for row in report["episodes"]}
    assert "original_sim_binary_unidentified" in by_trace[missing]["reasons"]
    assert "trace_missing_local" in by_trace[missing]["reasons"]
    assert by_trace[f"{condition}/traces/{trace.name}"]["seed"] == 7
    assert all(row["status"] == "blocked" for row in report["episodes"])

    evidence = tmp_path / "independent-run-record.json"
    evidence.write_text(json.dumps({"batch_id": batch.name, "sim_binary_sha256": sc.sha256(binary)}))
    identities = tmp_path / "identities.json"
    identities.write_text(json.dumps({str(batch.relative_to(root)): {
        "binary_path": str(binary), "sha256": sc.sha256(binary), "evidence_path": str(evidence)}}))
    report = sc.catalog(root, binary_records=identities)
    assert report["totals"]["replay_source_eligible"] == 1
    assert report["coverage"]["P3:fixture_condition"]["indexed_trace_paths"] == 2
    assert next(row for row in report["episodes"] if row["trace"] == missing)["status"] == "blocked"
    assert next(row for row in report["episodes"] if row["seed"] == 7)["status"] == "replay_source_eligible"
    output = tmp_path / "catalog.json"
    assert sc.main([str(root), "--source-binary-records", str(identities),
                    "--out", str(output)]) == 0
    assert json.loads(output.read_text())["totals"]["replay_source_eligible"] == 1
    with pytest.raises(SystemExit, match="2"):
        sc.main([str(root), "--out", str(batch / "manifest.json")])

    def reindex_changed_source():
        changed = [(sc.sha256(batch / "manifest.json"), "manifest.json"),
                   (sc.sha256(trace), f"{condition}/traces/{trace.name}"),
                   (sc.sha256(log), f"{condition}/logs/{log.name}"),
                   ("0" * 64, missing)]
        (batch / "SHA256SUMS").write_text(
            "".join(f"{digest}  {path}\n" for digest, path in changed))

    (batch / "manifest.json").write_text(json.dumps(
        {**json.loads(original_manifest),
         "runtime": {"simulator_sha256": "0" * 64}}))
    reindex_changed_source()
    assert "binary_digest_differs_from_manifest" in next(
        row for row in sc.catalog(root, binary_records=identities)["episodes"]
        if row["seed"] == 7)["reasons"]
    (batch / "manifest.json").write_text(original_manifest)

    (batch / "manifest.json").write_text(json.dumps(
        {**json.loads(original_manifest), "conditions": [condition, "other"]}))
    trace.write_text(json.dumps({**header, "condition_id": "other",
                                 "run_id": f"{batch.name}/other/seed-7"}) + "\n" +
                     json.dumps({"record_type": "step", "action_name": "terminal_state"}) + "\n")
    reindex_changed_source()
    reasons = next(row for row in sc.catalog(root, binary_records=identities)["episodes"]
                   if row["seed"] == 7)["reasons"]
    assert "trace_condition_mismatch" in reasons
    assert "trace_run_id_mismatch" in reasons
    (batch / "manifest.json").write_text(original_manifest)

    trace.write_text(json.dumps({**header, "run_id": "wrong-batch/fixture_condition/seed-7"}) +
                     "\n" + json.dumps({"record_type": "step", "action_name": "terminal_state"}) + "\n")
    reindex_changed_source()
    assert "trace_run_id_mismatch" in next(
        row for row in sc.catalog(root, binary_records=identities)["episodes"]
        if row["seed"] == 7)["reasons"]
    trace.write_text(json.dumps(header) + "\n" + json.dumps(
        {"record_type": "step", "action_name": "terminal_state"}) + "\n")

    for change in ({"git": {"commit": {"bad": "type"}}},
                   {"runtime": {"simulator_sha256": ["bad"]}},
                   {"conditions": condition}):
        (batch / "manifest.json").write_text(json.dumps(
            {**json.loads(original_manifest), **change}))
        reindex_changed_source()
        report = sc.catalog(root, binary_records=identities)
        assert "manifest_missing_or_invalid" in next(
            row for row in report["episodes"] if row["seed"] == 7)["reasons"]
        assert report["totals"]["replay_source_eligible"] == 0
    (batch / "manifest.json").write_text(original_manifest)
    reindex_changed_source()

    evidence.write_text(json.dumps({"batch_id": batch.name, "sim_binary_sha256": "0" * 64}))
    report = sc.catalog(root, binary_records=identities)
    assert "binary_identity_evidence_mismatch" in next(
        row for row in report["episodes"] if row["seed"] == 7)["reasons"]
    evidence.write_text(json.dumps({"batch_id": batch.name, "sim_binary_sha256": sc.sha256(binary)}))

    log.write_text("tampered\n")
    report = sc.catalog(root, binary_records=identities)
    assert report["totals"].get("replay_source_eligible", 0) == 0
    assert "companion_missing_or_mismatched" in next(
        row for row in report["episodes"] if row["seed"] == 7)["reasons"]
    log.write_text('RESULT_JSON: {"mode":"complete"}\n')
    (batch / "manifest.json").write_text(json.dumps(
        {"conditions": [condition], "git": {"commit": "changed-after-checksum"}}))
    report = sc.catalog(root, binary_records=identities)
    assert "manifest_hash_mismatch" in next(
        row for row in report["episodes"] if row["seed"] == 7)["reasons"]
    (batch / "manifest.json").write_text(original_manifest)
    (batch / "SHA256SUMS").write_text("".join(
        f"{digest}  {path}\n" for digest, path in entries if path != "manifest.json"))
    report = sc.catalog(root, binary_records=identities)
    assert "manifest_unindexed" in next(
        row for row in report["episodes"] if row["seed"] == 7)["reasons"]
    assert report["totals"]["replay_source_eligible"] == 0


def test_p6_source_catalog_rejects_unsafe_checksum_paths(tmp_path):
    root = tmp_path / "runs"
    batch = root / "reboot_p4_fixture"
    batch.mkdir(parents=True)
    (batch / "manifest.json").write_text('{"conditions":["c"],"git":{"commit":"x"}}')
    (batch / "SHA256SUMS").write_text(f"{'0' * 64}  ../escape/traces/x.jsonl\n")
    report = sc.catalog(root)
    assert report["episodes"] == []
    assert report["batches"][0]["checksum_errors"] == ["checksum_path_unsafe:1"]


def test_p6_source_catalog_reports_trace_gaps_before_binary_is_available(tmp_path):
    session = rs.Session(trace=tmp_path / "trace.jsonl", header={"config": "fog_r60_1x",
                         "clock_mode": "paused"}, steps=[])
    reasons = sc._trace_source_reasons(session)
    assert {"config_hash_missing", "seed_missing", "trace_schema_unsupported",
            "terminal_reference_missing"}.issubset(reasons)


def _row(**fields):
    row = {"record_type": "step", "agent_id": 0, "step": 1, "action_name": "move_to",
           "dispatched": True, "tick_before": 17, "tick_after": 18,
           "tool_args_json": '{"target_zone": 2}', "action_result": "pending",
           "tool_metadata": {"tick_before": 17, "tick_after": 18}}
    row.update(fields)
    return row


def test_the_landing_tick_of_model_seat_and_assigned_rows():
    assert rs.landing_tick(_row()) == (17, None)
    # Assigned clock: decided at 1, charged 16, landed at 17.
    assert rs.landing_tick(_row(decided_tick=1, assigned_charge_ticks=16)) == (17, None)
    # A human seat's row names its landing tick.
    seat = _row(seat="human", decided_tick=1, land_tick=17, assigned_charge_ticks=16)
    assert rs.landing_tick(seat) == (17, None)
    # Disagreements are reported, not smoothed over.
    _, problem = rs.landing_tick(_row(decided_tick=2, assigned_charge_ticks=16))
    assert "decided_tick 2 + charge 16 != 17" in problem
    _, problem = rs.landing_tick(_row(seat="human", decided_tick=1, land_tick=18))
    assert "land_tick 18 != tick_before 17" in problem


def test_only_commands_that_reached_the_sim_are_replayed():
    header = {"architecture": "per-agent"}
    rows = [
        _row(step=0, agent_id=1, tick_before=40, tool_metadata={"tick_before": 40, "tick_after": 41}),
        _row(step=1),
        # Refused before the sim: no tick metadata.
        _row(step=2, action_name="send_message", tool_metadata={"action_result": "rejected"}),
        # Billed but never landed.
        _row(step=3, dispatched=False, action_result="decision_not_landed", tool_metadata=None),
        # Not a command.
        _row(step=4, action_name="wait_for"),
        _row(step=5, action_name="seat_detached", dispatched=False),
    ]
    commands, problems = rs.landed_commands(header, rows, llm_agent.COMMAND_TOOLS)
    assert problems == []
    assert [(c.tick, c.agent_id, c.step) for c in commands] == [(17, 0, 1), (40, 1, 0)]
    # Per agent the scientist is the row's, whatever the arguments say.
    assert commands[0].args == {"target_zone": 2, "agent_id": 0}
    # Centralized: the arguments name the scientist.
    central = [_row(agent_id=1, tool_args_json='{"agent_id": 1, "target_zone": 3}')]
    commands, _ = rs.landed_commands({"architecture": "centralized"}, central,
                                     llm_agent.COMMAND_TOOLS)
    assert commands[0].agent_id == 1 and commands[0].args["target_zone"] == 3


def test_same_tick_commands_land_in_agent_id_order():
    rows = [_row(step=0, agent_id=1), _row(step=0, agent_id=0, action_name="gather",
                                           tool_args_json='{"resource_node": 9}')]
    commands, _ = rs.landed_commands({"architecture": "per-agent"}, rows,
                                     llm_agent.COMMAND_TOOLS)
    assert [c.agent_id for c in commands] == [0, 1]


def test_result_json_is_read_from_a_log_or_a_file(tmp_path):
    log = tmp_path / "run.log"
    log.write_text('noise\nRESULT_JSON: {"outcome": "win", "survival_ticks": 9}\nmore\n')
    assert rs.read_result(log)["outcome"] == "win"
    plain = tmp_path / "result.json"
    plain.write_text('{"outcome": "loss"}')
    assert rs.read_result(plain)["outcome"] == "loss"
    # A run directory's layout finds the log and the metrics by name.
    cell = tmp_path / "cell"
    for kind, suffix in (("traces", ".jsonl"), ("logs", ".log"), ("metrics", ".bin")):
        (cell / kind).mkdir(parents=True)
        (cell / kind / f"r_s1{suffix}").write_text("")
    trace = cell / "traces" / "r_s1.jsonl"
    assert rs._discover(trace, "logs", ".log") == cell / "logs" / "r_s1.log"
    assert rs._discover(trace, "metrics", ".bin") == cell / "metrics" / "r_s1.bin"
    assert rs._discover(tmp_path / "x.jsonl", "logs", ".log") is None


def test_archived_gzip_trace_discovers_its_companion_files(tmp_path):
    cell = tmp_path / "cell"
    for kind in ("traces", "logs", "metrics"):
        (cell / kind).mkdir(parents=True)
    trace = cell / "traces" / "r_s1.jsonl.gz"
    with gzip.open(trace, "wt") as output:
        output.write('{"record_type":"episode_header","config":"fog_r60_1x"}\n')
    (cell / "logs" / "r_s1.log").write_text("RESULT_JSON: {}\n")
    (cell / "metrics" / "r_s1.bin").write_bytes(b"")
    assert rs._read_jsonl(trace)[0]["config"] == "fog_r60_1x"
    assert rs._discover(trace, "logs", ".log").name == "r_s1.log"
    assert rs._discover(trace, "metrics", ".bin").name == "r_s1.bin"


def test_p6_requires_source_config_and_binary_digests(tmp_path):
    trace = tmp_path / "trace.jsonl"
    trace.write_text("{}\n")
    binary = tmp_path / "sim"
    binary.write_bytes(b"binary")
    binary.chmod(0o755)
    header = {"config": "fog_r60_1x", "seed": 1, "trace_schema_version": 2,
              "clock_mode": "paused"}
    session = rs.Session(trace=trace, header=header, steps=[])
    with pytest.raises(rs.NotReplayable, match="config hash"):
        rt.check_eligible(session, binary, rt.sha256_file(binary))
    header["config_sha256"] = rs._config_sha256("fog_r60_1x")
    with pytest.raises(rs.NotReplayable, match="sim binary sha256"):
        rt.check_eligible(session, binary, "0" * 64)
    with pytest.raises(rs.NotReplayable, match="no terminal score"):
        rt.check_eligible(session, binary, rt.sha256_file(binary))


def test_p6_cli_records_a_blocked_source(tmp_path, capsys):
    trace = tmp_path / "trace.jsonl"
    trace.write_text(json.dumps({"record_type": "episode_header", "config": "fog_r60_1x",
                                 "seed": 7, "trace_schema_version": 2}) + "\n")
    binary = tmp_path / "sim"
    binary.write_bytes(b"binary")
    binary.chmod(0o755)
    out = tmp_path / "bundle"
    assert rt.main([str(trace), "--sim-binary", str(binary),
                    "--source-sim-sha256", rt.sha256_file(binary),
                    "--source-runner-commit", "fixture", "--out-dir", str(out)]) == 2
    report = json.loads((out / "report.json").read_text())
    assert report["status"] == "blocked" and report["seed"] == 7
    assert "config hash" in report["reason"]
    assert "NOT REPLAYABLE" in capsys.readouterr().err


def test_p6_manifest_commit_cannot_be_overridden(tmp_path):
    batch = tmp_path / "batch"
    trace = batch / "cell" / "traces" / "trace.jsonl"
    trace.parent.mkdir(parents=True)
    trace.write_text("{}\n")
    (batch / "manifest.json").write_text('{"git":{"commit":"original"}}')
    metrics = tmp_path / "metrics.bin"
    metrics.write_bytes(b"")
    binary = tmp_path / "sim"
    binary.write_bytes(b"binary")
    binary.chmod(0o755)
    session = rs.Session(trace=trace, header={
        "config": "fog_r60_1x", "config_sha256": rs._config_sha256("fog_r60_1x"),
        "seed": 1, "trace_schema_version": 2}, steps=[], metrics_path=metrics)
    with pytest.raises(rs.NotReplayable, match="disagrees with manifest"):
        rt.reproduce(session, sim_binary=binary, source_sim_sha256=rt.sha256_file(binary),
                     source_runner_commit="other")


@pytest.mark.parametrize("contents,reason", [
    ([], "source manifest must be a JSON object"),
    ({"git": []}, "source manifest git must be an object"),
    ({"git": {"commit": "recorded"}, "runtime": []},
     "source manifest runtime must be an object"),
])
def test_p6_malformed_archive_manifest_yields_blocked_report(
        tmp_path, monkeypatch, contents, reason):
    trace = tmp_path / "trace.jsonl"
    trace.write_text("fixture trace\n")
    metrics = tmp_path / "metrics.bin"
    metrics.write_bytes(b"metrics")
    binary = tmp_path / "sim"
    binary.write_bytes(b"binary")
    binary.chmod(0o755)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps(contents))
    session = rs.Session(trace=trace, header={
        "config": "fog_r60_1x", "config_sha256": rs._config_sha256("fog_r60_1x"),
        "seed": 1, "trace_schema_version": 2}, steps=[], metrics_path=metrics)
    monkeypatch.setattr(rt.replay, "load_session", lambda *args, **kwargs: session)
    out = tmp_path / "bundle"
    assert rt.main([str(trace), "--sim-binary", str(binary),
                    "--source-sim-sha256", rt.sha256_file(binary),
                    "--source-manifest", str(manifest),
                    "--source-checksums", str(tmp_path / "SHA256SUMS"),
                    "--source-artifact-prefix", "cell",
                    "--out-dir", str(out)]) == 2
    report = json.loads((out / "report.json").read_text())
    assert report["status"] == "blocked" and report["reason"] == reason


def test_p6_flat_archive_manifest_and_checksum_index_are_pinned(tmp_path):
    trace = tmp_path / "source.jsonl"
    trace.write_text("source trace\n")
    result = tmp_path / "source.log"
    result.write_text("terminal result\n")
    metrics = tmp_path / "source.bin"
    metrics.write_bytes(b"metrics")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "batch_id": "batch", "conditions": ["cell"],
        "git": {"commit": "recorded"},
        "runtime": {"simulator_sha256": "a" * 64},
    }))
    paths = {"manifest.json": manifest, "cell/traces/source.jsonl": trace,
             "cell/logs/source.log": result, "cell/metrics/source.bin": metrics}
    index_path = tmp_path / "SHA256SUMS"
    index_path.write_text("".join(f"{rt.sha256_file(path)}  {name}\n"
                                  for name, path in paths.items()))
    session = rs.Session(trace=trace, result_path=result, metrics_path=metrics,
                         header={"condition_id": "cell", "run_id": "batch/cell/seed-1"},
                         steps=[])
    kwargs = {"manifest": manifest, "checksums": index_path,
              "artifact_prefix": "cell", "source_sim_sha256": "a" * 64,
              "runner_commit": "recorded"}
    verified = rt.verify_archive_index(session, **kwargs)
    assert verified["manifest"]["sha256"] == rt.sha256_file(manifest)
    assert verified["checksums"]["sha256"] == rt.sha256_file(index_path)
    assert verified["artifacts"]["trace"]["relative_path"] == "cell/traces/source.jsonl"
    with pytest.raises(rs.NotReplayable, match="sim binary digest differs"):
        rt.verify_archive_index(session, **{**kwargs, "source_sim_sha256": "b" * 64})
    trace.write_text("changed trace\n")
    with pytest.raises(rs.NotReplayable, match="trace hash differs"):
        rt.verify_archive_index(session, **kwargs)
    trace.write_text("source trace\n")
    index_path.write_text(index_path.read_text().replace(
        rt.sha256_file(manifest), "0" * 64, 1))
    with pytest.raises(rs.NotReplayable, match="manifest hash differs"):
        rt.verify_archive_index(session, **kwargs)


@pytest.mark.parametrize("manifest_change,reason", [
    ({"git": {"commit": {"sha": "recorded"}}},
     "source manifest git.commit must be a nonempty string"),
    ({"git": {"commit": ""}},
     "source manifest git.commit must be a nonempty string"),
    ({"runtime": {"simulator_sha256": {"sha": "a" * 64}}},
     "source manifest simulator_sha256 must be SHA-256 hex"),
    ({"runtime": {"simulator_sha256": "a" * 63}},
     "source manifest simulator_sha256 must be SHA-256 hex"),
    ({"conditions": "cell"},
     "source manifest conditions must be a list of names"),
    ({"conditions": ["cell", 3]},
     "source manifest conditions must be a list of names"),
    ({"conditions": ["other_cell"]},
     "archive manifest batch or condition differs"),
])
def test_p6_checksum_valid_index_rejects_malformed_manifest_provenance(
        tmp_path, manifest_change, reason):
    trace = tmp_path / "trace.jsonl"
    trace.write_text("source trace\n")
    manifest = tmp_path / "manifest.json"
    data = {"batch_id": "batch", "conditions": ["cell"],
            "git": {"commit": "recorded"},
            "runtime": {"simulator_sha256": "a" * 64}}
    data.update(manifest_change)
    manifest.write_text(json.dumps(data))
    checksums = tmp_path / "SHA256SUMS"
    checksums.write_text(
        f"{rt.sha256_file(manifest)}  manifest.json\n"
        f"{rt.sha256_file(trace)}  cell/traces/trace.jsonl\n")
    session = rs.Session(trace=trace, header={
        "condition_id": "cell", "run_id": "batch/cell/seed-1"}, steps=[])
    with pytest.raises(rs.NotReplayable, match=reason):
        rt.verify_archive_index(session, manifest=manifest, checksums=checksums,
                                artifact_prefix="cell", source_sim_sha256="a" * 64,
                                runner_commit="recorded")


def test_p6_archive_prefix_must_match_source_condition(tmp_path):
    trace = tmp_path / "trace.jsonl"
    trace.write_text("source trace\n")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "batch_id": "batch", "conditions": ["cell_a", "cell_b"],
        "git": {"commit": "recorded"},
        "runtime": {"simulator_sha256": "a" * 64}}))
    checksums = tmp_path / "SHA256SUMS"
    checksums.write_text(
        f"{rt.sha256_file(manifest)}  manifest.json\n"
        f"{rt.sha256_file(trace)}  cell_b/traces/trace.jsonl\n")
    session = rs.Session(trace=trace, header={
        "condition_id": "cell_a", "run_id": "batch/cell_a/seed-1"}, steps=[])
    with pytest.raises(rs.NotReplayable, match="artifact prefix differs from source condition"):
        rt.verify_archive_index(session, manifest=manifest, checksums=checksums,
                                artifact_prefix="cell_b", source_sim_sha256="a" * 64,
                                runner_commit="recorded")
    session.header["run_id"] = "batch/cell_b/seed-1"
    with pytest.raises(rs.NotReplayable, match="archive manifest batch or condition differs"):
        rt.verify_archive_index(session, manifest=manifest, checksums=checksums,
                                artifact_prefix="cell_a", source_sim_sha256="a" * 64,
                                runner_commit="recorded")


def test_p6_pair_rejects_missing_lineage_without_a_sim(tmp_path):
    import msgpack

    binary = tmp_path / "sim"
    binary.write_bytes(b"binary")
    snapshot = msgpack.packb({"format_version": 1, "protocol_version": 1,
                              "config_fingerprint": 1, "seed": 1, "tick": 3,
                              "archetype_order": [], "entities": {}})
    with pytest.raises(ValueError, match="source lineage"):
        cp.run_pair(config="fog_r60_1x", seed=1, tick_rate=60,
                    snapshot=snapshot, schedule=[], end_tick=4,
                    sim_binary=binary, source={}, controller_version="fixture-v1",
                    pair_id="free")
    with pytest.raises(ValueError, match="differs from source lineage"):
        cp.run_pair(config="fog_r60_1x", seed=1, tick_rate=60,
                    snapshot=snapshot, schedule=[], end_tick=4,
                    sim_binary=binary, source={
                        "config_sha256": rs._config_sha256("fog_r60_1x"),
                        "sim_binary": {"sha256": "0" * 64}},
                    controller_version="fixture-v1", pair_id="free")
    source = {"config": "fog_r60_1x", "config_sha256": rs._config_sha256("fog_r60_1x"),
              "sim_binary": {"sha256": rt.sha256_file(binary)},
              "seed": 1, "tick_rate": 60}
    with pytest.raises(ValueError, match="config name differs"):
        cp.run_pair(config="fog_r60_1x", seed=1, tick_rate=60,
                    snapshot=snapshot, schedule=[], end_tick=4,
                    sim_binary=binary, source={**source, "config": "other"},
                    controller_version="fixture-v1", pair_id="free")
    with pytest.raises(ValueError, match="tick rate differs"):
        cp.run_pair(config="fog_r60_1x", seed=1, tick_rate=60,
                    snapshot=snapshot, schedule=[], end_tick=4,
                    sim_binary=binary, source={**source, "tick_rate": 2},
                    controller_version="fixture-v1", pair_id="free")


def test_p6_pair_rejects_unrelated_snapshot_under_a_passed_source_report(tmp_path):
    import hashlib
    import msgpack
    from tools.engine.witness import canonical_snapshot

    binary = tmp_path / "sim"
    binary.write_bytes(b"binary")
    source = {"config": "fog_r60_1x", "seed": 1, "tick_rate": 60,
              "clock_mode": "paused",
              "config_sha256": rs._config_sha256("fog_r60_1x"),
              "sim_binary": {"sha256": rt.sha256_file(binary)}}
    world = {"format_version": 1, "protocol_version": 1,
             "config_fingerprint": 1, "seed": 1, "tick": 3,
             "archetype_order": [], "entities": {},
             "resources": {"rngs": {"streams": [{
                 "name": "fauna", "stream_id": 1,
                 "word_pos_hi": 0, "word_pos_lo": 0}]}}}
    expected = msgpack.packb(world, use_bin_type=True)
    unrelated = msgpack.packb({**world, "entities": {"agents": []}}, use_bin_type=True)
    assert expected != unrelated
    report = {"schema_version": 1, "passed": True, "timeline_equal": True,
              "raw_snapshot_hashes_equal": True, "missing_capture_ticks": [],
              "condition": "free-source", "seed": 1, "source": source,
              "timeline": [{"tick": 3,
                            "raw_sha256": hashlib.sha256(expected).hexdigest(),
                            "canonical_sha256": hashlib.sha256(
                                canonical_snapshot(expected)).hexdigest()}]}
    report_path = tmp_path / "report.json"
    report_path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="branch snapshot differs"):
        cp.run_pair(config="fog_r60_1x", seed=1, tick_rate=60,
                    snapshot=unrelated, schedule=[], end_tick=4,
                    sim_binary=binary, source=source, source_replay_report=report_path,
                    controller_version="fixture-v1", pair_id="forged")
    with pytest.raises(ValueError, match="branch snapshot differs"):
        ca.run_counterfactual(ca.ForkRequest(
            config="fog_r60_1x", seed=1, tick_rate=60,
            snapshot=unrelated, schedule=(), end_tick=4,
            sim_binary=binary, source=source, source_replay_report=report_path,
            controller_version="fixture-v1", pair_id="forged-api",
            intervention_tick=3, command=ca.SendNote(0, 1, "note")))
    with pytest.raises(ValueError, match="historical source requires"):
        cp.run_pair(config="fog_r60_1x", seed=1, tick_rate=60,
                    snapshot=expected, schedule=[], end_tick=4,
                    sim_binary=binary, source=source,
                    controller_version="fixture-v1", pair_id="unbound")
    lineage = cp._source_replay_lineage(source, report_path, 3, expected)
    assert lineage["kind"] == "verified_start_snapshot"
    assert lineage["continuation"] == "caller_schedule_unverified"
    assert lineage["report_sha256"] == rt.sha256_file(report_path)
    report["raw_snapshot_hashes_equal"] = False
    report["terminal_transport_difference"] = True
    report_path.write_text(json.dumps(report))
    assert cp._source_replay_lineage(source, report_path, 3, expected)["kind"] == \
        "verified_start_snapshot"
    report.pop("terminal_transport_difference")
    report_path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="did not verify this source"):
        cp._source_replay_lineage(source, report_path, 3, expected)
    report["raw_snapshot_hashes_equal"] = True
    # The P6.1 report has a different next-tick state. An empty caller
    # schedule can still pass its own null gate, but must never claim that
    # the post-fork control is the historical continuation.
    after = msgpack.packb({**world, "tick": 4, "entities": {"agents": []}},
                          use_bin_type=True)
    report["timeline"].append({"tick": 4, "raw_sha256": "0" * 64,
                               "canonical_sha256": "0" * 64})
    report_path.write_text(json.dumps(report))
    with mock.patch.object(cp, "_run_branch", return_value=(
            [cp._row(3, expected), cp._row(4, after)], [expected, after])):
        fork = cp.run_pair(config="fog_r60_1x", seed=1, tick_rate=60,
                           snapshot=expected, schedule=[], end_tick=4,
                           sim_binary=binary, source=source,
                           source_replay_report=report_path,
                           controller_version="fixture-v1", pair_id="new-schedule")
    assert fork["passed"]
    assert not fork["historical_continuation_verified"]
    assert fork["lineage"]["baseline_schedule_provenance"] == \
        "caller_supplied_unverified"
    assert fork["null"]["control"][1]["canonical_sha256"] != \
        report["timeline"][1]["canonical_sha256"]
    report["passed"] = False
    report_path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="did not verify this source"):
        cp._source_replay_lineage(source, report_path, 3, expected)
    report["passed"] = True
    report["timeline"][0]["canonical_sha256"] = "0" * 64
    report_path.write_text(json.dumps(report))
    with pytest.raises(ValueError, match="branch snapshot differs"):
        cp._source_replay_lineage(source, report_path, 3, expected)


def test_r2_api_refuses_unsupported_forks_before_starting_a_sim(tmp_path):
    from dataclasses import replace

    import msgpack

    snapshot = msgpack.packb({"format_version": 1, "protocol_version": 1,
                              "config_fingerprint": 1, "seed": 1, "tick": 3,
                              "archetype_order": [], "entities": {},
                              "resources": {"rngs": {"streams": [{
                                  "name": "fauna", "stream_id": 1,
                                  "word_pos_hi": 0, "word_pos_lo": 0}]}}})
    request = ca.ForkRequest(
        config="fog_r60_1x", seed=1, tick_rate=60, snapshot=snapshot,
        schedule=(), end_tick=5, sim_binary=tmp_path / "sim",
        source={"clock_mode": "realtime"}, controller_version="fixed-wire-v1",
        pair_id="free", intervention_tick=3,
        command=ca.SendNote(sender=0, target=1, text="hello"))
    with pytest.raises(ca.UnsupportedFork, match="paused source clock"):
        ca.run_counterfactual(request)
    paused = replace(request, source={"clock_mode": "paused"})
    with pytest.raises(ca.UnsupportedFork, match="only typed"):
        ca.run_counterfactual(replace(paused, command={"SendMessage": {}}))
    with pytest.raises(ca.UnsupportedFork, match="overlaps"):
        ca.run_counterfactual(replace(paused, schedule=(cp.Dispatch(3, 0, {"Noop": {}}),)))
    with pytest.raises(ca.UnsupportedFork, match="outside the fork interval"):
        ca.run_counterfactual(replace(paused, intervention_tick=5))
    with pytest.raises(ca.UnsupportedFork, match="120 UTF-8 bytes"):
        ca.run_counterfactual(replace(paused, command=ca.SendNote(0, 1, "é" * 61)))
    with pytest.raises(ca.UnsupportedFork, match="invalid snapshot header"):
        ca.run_counterfactual(replace(paused, snapshot=b"not a snapshot"))
    for command in (ca.Move(True, 0, 0), ca.Move(0, float("nan"), 0),
                    ca.Move(0, float("inf"), 0), ca.Move(0, 10**400, 0)):
        with pytest.raises(ca.UnsupportedFork, match="move (agent|coordinates)"):
            ca.run_counterfactual(replace(paused, command=command))
    for command in (ca.Gather(True, 0), ca.Gather(0, True), ca.Gather(0, -1),
                    ca.Gather(0, 2**64)):
        with pytest.raises(ca.UnsupportedFork, match="gather (agent|node)"):
            ca.run_counterfactual(replace(paused, command=command))
    with pytest.raises(ca.UnsupportedFork, match="overlaps"):
        ca.run_counterfactual(replace(paused, command=ca.Gather(0, 7),
                                     schedule=(cp.Dispatch(3, 0, {"Noop": {}}),)))
    with pytest.raises(ca.UnsupportedFork, match="overlaps"):
        ca.run_counterfactual(replace(paused, command=ca.Move(0, 0, -90),
                                     schedule=(cp.Dispatch(3, 0, {"Noop": {}}),)))
    with pytest.raises(ca.UnsupportedFork, match="comparison seat"):
        ca.run_counterfactual(replace(paused, command=ca.Move(0, 0, -90),
                                     compare_seat=True))


def test_p6_view_bridge_rejects_an_unverified_source(tmp_path):
    binary = tmp_path / "sim"
    binary.write_bytes(b"binary")
    session = rs.Session(trace=tmp_path / "trace.jsonl", header={}, steps=[])
    with pytest.raises(rs.NotReplayable, match="pinned sim binary"):
        rv.check_source(session, {}, binary, {1})


def test_p6_view_bridge_verifies_flat_archive_index(tmp_path):
    binary = tmp_path / "sim"
    binary.write_bytes(b"binary")
    binary.chmod(0o755)
    trace = tmp_path / "trace.jsonl"
    trace.write_text("trace\n")
    metrics = tmp_path / "metrics.bin"
    metrics.write_bytes(b"metrics")
    header = {"config": "fog_r60_1x", "config_sha256": rs._config_sha256("fog_r60_1x"),
              "seed": 1, "tick_rate": 2, "clock_mode": "paused",
              "trace_schema_version": 2, "condition_id": "cell",
              "run_id": "batch/cell/seed-1"}
    session = rs.Session(trace=trace, header=header, steps=[], metrics_path=metrics)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({
        "batch_id": "batch", "conditions": ["cell"],
        "git": {"commit": "recorded"},
        "runtime": {"simulator_sha256": rt.sha256_file(binary)},
    }))
    checksums = tmp_path / "SHA256SUMS"
    checksums.write_text("".join(
        f"{rt.sha256_file(path)}  {name}\n" for name, path in (
            ("manifest.json", manifest), ("cell/traces/trace.jsonl", trace),
            ("cell/metrics/metrics.bin", metrics))))
    archive = rt.verify_archive_index(
        session, manifest=manifest, checksums=checksums, artifact_prefix="cell",
        source_sim_sha256=rt.sha256_file(binary), runner_commit="recorded")
    source = rt.source_provenance(session, binary, manifest, "recorded", archive)
    assert source["run_id"] == "batch/cell/seed-1"
    report = {"schema_version": 1, "passed": True, "timeline_equal": True,
              "condition": "cell",
              "source": source, "timeline": [{"tick": 1, "canonical_sha256": "a" * 64}]}
    assert rv.check_source(session, report, binary, {1}) == {1: "a" * 64}
    renamed = copy.deepcopy(report)
    renamed["condition"] = "other_cell"
    with pytest.raises(rs.NotReplayable, match="condition differs"):
        rv.check_source(session, renamed, binary, {1})
    checksums.write_text(checksums.read_text() + "0" * 64 + "  other\n")
    with pytest.raises(rs.NotReplayable, match="archive index differs"):
        rv.check_source(session, report, binary, {1})


def test_realtime_runs_and_changed_configs_are_not_replayable():
    with pytest.raises(rs.NotReplayable, match="realtime"):
        rs.check_replayable({"config": "fog_r60_1x", "clock_mode": "realtime"})
    with pytest.raises(rs.NotReplayable, match="changed"):
        rs.check_replayable({"config": "fog_r60_1x", "config_sha256": "0" * 64})
    with pytest.raises(rs.NotReplayable, match="Lua world-rule mod"):
        rs.check_replayable({"config": "fog_r60_1x", "lua_mod": "function tick() end"})
    rs.check_replayable({"config": "fog_r60_1x",
                         "config_sha256": rs._config_sha256("fog_r60_1x")})


def test_p6_offline_capture_requires_an_exact_filtered_tick(tmp_path):
    fixture = _ROOT / "thaw-viewer" / "tests" / "seat_fixtures" / "session_fog_r60.jsonl"
    prefix, view = oc.seat_prefix(fixture, seat=0, tick=1)
    assert view["seq"] == 5  # the last tick-1 view after the hello
    assert all(json.loads(line)["seq"] <= 5 for line in prefix.splitlines())
    with pytest.raises(ValueError, match="no filtered post-tick view"):
        oc.seat_prefix(fixture, seat=0, tick=2)
    with pytest.raises(ValueError, match="requested seat"):
        oc.seat_prefix(fixture, seat=1, tick=1)
    rows = [json.loads(line) for line in fixture.read_text().splitlines()[:5]]
    repeated_hello = {**rows[3], "seq": 6}
    repeated_view = {**rows[4], "seq": 7}
    reconnect = tmp_path / "reconnect.jsonl"
    reconnect.write_text("".join(json.dumps(row) + "\n" for row in
                                 [*rows, repeated_hello, repeated_view]))
    repeated_prefix, repeated = oc.seat_prefix(reconnect, seat=0, tick=1)
    assert repeated["seq"] == 7 and repeated_prefix.count(b'"type":"hello"') == 2
    end = next(json.loads(line) for line in fixture.read_text().splitlines()
               if json.loads(line).get("type") == "end")
    end["seq"] = 6
    reconnect.write_text("".join(json.dumps(row) + "\n" for row in
                                 [*rows, end, repeated_hello, repeated_view]))
    with pytest.raises(ValueError, match="end message and postgame overlay"):
        oc.seat_prefix(reconnect, seat=0, tick=1)
    changed_hello = {**repeated_hello, "session_id": "another-session"}
    reconnect.write_text("".join(json.dumps(row) + "\n" for row in
                                 [*rows, changed_hello, repeated_view]))
    with pytest.raises(ValueError, match="changes seat or session"):
        oc.seat_prefix(reconnect, seat=0, tick=1)
    wrong_view = copy.deepcopy(rows[4])
    wrong_view["obs"]["agent"]["id"] = 1
    correct_view = copy.deepcopy(rows[4])
    correct_view["seq"] = 6
    misrouted = tmp_path / "misrouted.jsonl"
    misrouted.write_text("".join(json.dumps(row) + "\n" for row in
                                 [*rows[:4], wrong_view, correct_view]))
    with pytest.raises(ValueError, match="seat view scientist"):
        oc.seat_prefix(misrouted, seat=0, tick=1)
    with pytest.raises(ValueError, match="declared interval"):
        oc.capture_series(seat_messages=fixture, snapshot_dir=tmp_path,
                          viewer_binary=tmp_path / "viewer", seat=0, ticks=[1, 35],
                          interval=35, size=(640, 480), out_dir=tmp_path / "out")
    blocked = tmp_path / "blocked"
    assert oc.main(["--seat-messages", str(fixture), "--world-snapshot", str(tmp_path / "x"),
                    "--viewer-binary", str(tmp_path / "viewer"), "--seat", "0",
                    "--tick", "2", "--out-dir", str(blocked)]) == 2
    assert json.loads((blocked / "report.json").read_text())["status"] == "blocked"


def test_p6_parallel_capture_keeps_tick_order_and_validates_before_render(tmp_path, monkeypatch):
    import threading

    ticks = [1, 11, 21]
    snapshots = tmp_path / "snapshots"
    snapshots.mkdir()
    for tick in ticks:
        (snapshots / f"tick_{tick:08d}.msgpack").write_bytes(str(tick).encode())
    monkeypatch.setattr(oc, "seat_prefix", lambda *args, **kwargs: (b"prefix", {}))
    monkeypatch.setattr(oc, "_world_record", lambda raw, tick: {"tick": tick})
    first_started = threading.Event()
    second_started = threading.Event()
    completed = []

    def fake_capture(**kwargs):
        tick = kwargs["tick"]
        if tick == 1:
            first_started.set()
            assert second_started.wait(5)
        elif tick == 11:
            assert first_started.wait(5)
            completed.append(tick)
            second_started.set()
        else:
            completed.append(tick)
        if tick == 1:
            completed.append(tick)
        return {"tick": tick, "passed": True}

    monkeypatch.setattr(oc, "capture", fake_capture)
    report = oc.capture_series(
        seat_messages=tmp_path / "seat.jsonl", snapshot_dir=snapshots,
        viewer_binary=tmp_path / "viewer", seat=0, ticks=ticks,
        interval=10, size=(640, 480), out_dir=tmp_path / "rendered", workers=2)
    assert completed.index(11) < completed.index(1)
    assert [frame["tick"] for frame in report["frames"]] == ticks

    with pytest.raises(ValueError, match="workers must be 1 or 2"):
        oc.capture_series(
            seat_messages=tmp_path / "seat.jsonl", snapshot_dir=snapshots,
            viewer_binary=tmp_path / "viewer", seat=0, ticks=ticks,
            interval=10, size=(640, 480), out_dir=tmp_path / "no_workers",
            workers=0)
    assert not (tmp_path / "no_workers").exists()
    with pytest.raises(ValueError, match="workers must be 1 or 2"):
        oc.capture_series(
            seat_messages=tmp_path / "seat.jsonl", snapshot_dir=snapshots,
            viewer_binary=tmp_path / "viewer", seat=0, ticks=ticks,
            interval=10, size=(640, 480), out_dir=tmp_path / "too_many_workers",
            workers=3)
    assert not (tmp_path / "too_many_workers").exists()

    (snapshots / "tick_00000021.msgpack").unlink()
    with pytest.raises(FileNotFoundError):
        oc.capture_series(
            seat_messages=tmp_path / "seat.jsonl", snapshot_dir=snapshots,
            viewer_binary=tmp_path / "viewer", seat=0, ticks=ticks,
            interval=10, size=(640, 480), out_dir=tmp_path / "invalid")
    assert not (tmp_path / "invalid").exists()


@requires_sim
@pytest.mark.skipif(not os.environ.get("THAW_VIEWER_BINARY"),
                    reason="set THAW_VIEWER_BINARY to run the native pixel gate")
@pytest.mark.parametrize("camera", ["follow", "ego"])
def test_p6_hidden_route_change_keeps_actual_seat_pixels(tmp_path, monkeypatch, camera):
    """A hidden route changed in the world leaves the seat's pixels byte-equal.

    The ego case renders the first-person camera (world only). Only route
    changes are accepted by ``hidden_route_delta``, and route-only suffices
    for fauna and teammates too: the viewer never receives the world
    snapshot, whose path is asserted absent from every viewer command line
    below. Hidden fauna or teammate truth could reach pixels only through
    the filtered seat prefix, which is byte-identical for both worlds here
    and whose typed boundary the viewer's unit tests cover.
    """
    import msgpack
    import subprocess
    from openreward.sim_manager import SimManager
    from openreward.zmq_bridge import ZmqBridge
    from tools.engine.snapshot import take_snapshot

    fixture = _ROOT / "thaw-viewer" / "tests" / "seat_fixtures" / "session_fog_r60.jsonl"
    _, view = oc.seat_prefix(fixture, seat=0, tick=1)
    manager = SimManager("fog_r60_1x", tick_rate=60, realtime=False, seed=7,
                         synchronous=True)
    manager.start()
    bridge = ZmqBridge(manager.ports)
    try:
        bridge.register_all(manager.agent_count)
        assert bridge.request_advance_ticks(1)["status"] == "ok"
        bridge.wait_for_requested_tick()
        tick, source = take_snapshot(bridge)
        assert tick == 1
        assert bridge.request_advance_ticks(34)["status"] == "ok"
        bridge.wait_for_requested_tick()
        later_tick, later = take_snapshot(bridge)
        assert later_tick == 35
    finally:
        bridge.close()
        manager.stop()
    visible = {route["route_id"] for route in view["obs"]["visible_routes"]}
    world = msgpack.unpackb(source, raw=False, strict_map_key=False)
    route = next(row for row in world["entities"]["routes"]
                 if row["components"]["route_id"] not in visible)
    changed_id = route["components"]["route_id"]
    route["components"]["terrain"] = "Flooded"
    route["components"]["traversable"] = False
    route["components"]["thaw_state"]["level"] = 1.0
    changed = msgpack.packb(world, use_bin_type=True)
    visible_world = msgpack.unpackb(source, raw=False, strict_map_key=False)
    visible_route = next(row for row in visible_world["entities"]["routes"]
                         if row["components"]["route_id"] in visible)
    visible_route["components"]["traversable"] = False
    with pytest.raises(ValueError, match="visible route"):
        oc.hidden_route_delta(source, msgpack.packb(visible_world, use_bin_type=True), view)
    source_path = tmp_path / "source.msgpack"
    changed_path = tmp_path / "hidden_changed.msgpack"
    source_path.write_bytes(source)
    changed_path.write_bytes(changed)
    commands = []
    real_run = subprocess.run

    def spy_run(command, *args, **kwargs):
        commands.append([str(part) for part in command])
        return real_run(command, *args, **kwargs)

    monkeypatch.setattr(oc.subprocess, "run", spy_run)
    report = oc.capture(
        seat_messages=fixture, world_snapshot=source_path,
        viewer_binary=Path(os.environ["THAW_VIEWER_BINARY"]), seat=0, tick=1,
        size=(640, 480), wait_frames=120, out_dir=tmp_path / "rendered",
        alternate_hidden_snapshot=changed_path, camera=camera)
    assert report["passed"], json.dumps(report, indent=2)[:3000]
    viewer_runs = [c for c in commands if "--seat-capture" in c]
    assert len(viewer_runs) == 2
    for command in viewer_runs:
        assert not any(source_path.name in part or changed_path.name in part
                       or part.endswith(".msgpack") for part in command), command
        assert ("--camera" in command) == (camera == "ego")
        if camera == "ego":
            assert command[command.index("--camera") + 1] == "ego"
            assert "--world-only" in command
    assert report["camera"] == ("scientist_ego" if camera == "ego" else "scientist_follow_snap")
    control = report["hidden_route_control"]
    assert control["changed_hidden_routes"] == [changed_id]
    assert control["pixels_equal"]
    assert control["seat_prefix_sha256"] == report["seat_prefix_sha256"]
    assert report["frame"]["pixel_sha256"] == control["alternate_frame"]["pixel_sha256"]
    snapshots = tmp_path / "snapshots"
    snapshots.mkdir()
    (snapshots / "tick_00000001.msgpack").write_bytes(source)
    (snapshots / "tick_00000035.msgpack").write_bytes(later)
    series = oc.capture_series(
        seat_messages=fixture, snapshot_dir=snapshots,
        viewer_binary=Path(os.environ["THAW_VIEWER_BINARY"]), seat=0,
        ticks=[1, 35], interval=34, size=(640, 480),
        out_dir=tmp_path / "series", wait_frames=120, camera=camera)
    assert series["passed"] and series["ticks"] == [1, 35]
    assert [frame["tick"] for frame in series["frames"]] == [1, 35]
    assert all(frame["frame"]["size"] == [640, 480] for frame in series["frames"])
    assert series["frames"][0]["frame"]["pixel_sha256"] != \
        series["frames"][1]["frame"]["pixel_sha256"]


def _null_frame_fixture(tmp_path, *, command_at_branch=False):
    """Minimal hashed reports for the pure refusal gate, with no renderer."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    branch_tick, tick = 3, 4
    trace = tmp_path / "trace.jsonl"
    rows = [{"record_type": "episode_header", "architecture": "per-agent"}]
    if command_at_branch:
        rows.append({"record_type": "step", "action_name": "send_message",
                     "agent_id": 0, "dispatched": True, "tick_before": branch_tick,
                     "tick_after": tick, "tool_metadata": {"tick_after": tick},
                     "tool_args_json": json.dumps({"text": "changed"})})
    trace.write_text("".join(json.dumps(row) + "\n" for row in rows))
    snapshots = {}
    timeline = []
    for at in (branch_tick, tick):
        raw = msgpack.packb({"tick": at, "entities": {}}, use_bin_type=True)
        snapshots[at] = raw
        timeline.append({"tick": at, "raw_sha256": hashlib.sha256(raw).hexdigest(),
                         "canonical_sha256": hashlib.sha256(
                             canonical_snapshot(raw)).hexdigest()})
    source = {"schema_version": 1, "condition": "free", "seed": 7,
              "passed": True, "timeline_equal": True,
              "raw_snapshot_hashes_equal": True, "missing_capture_ticks": [],
              "timeline": timeline,
              "source": {"artifacts": {"trace": {"sha256": rt.sha256_file(trace)}},
                         "sim_binary": {"sha256": "a" * 64}}}
    source_path = tmp_path / "source.json"
    source_path.write_text(json.dumps(source) + "\n")
    seat_file = tmp_path / "seat_0.jsonl"
    seat_file.write_text("".join(json.dumps(row) + "\n" for row in [
        {"type": "hello", "seat": 0, "session_id": "free"},
        {"type": "view", "seq": 2, "tick": tick,
         "obs": {"tick": tick, "agent": {"id": 0}, "visible_routes": []}}]))
    views = {"schema_version": 1, "passed": True, "condition": "free", "seed": 7,
             "source_report_sha256": rt.sha256_file(source_path),
             "source_trace_sha256": rt.sha256_file(trace),
             "source_sim_sha256": "a" * 64, "seat_ids": [0],
             "projection_sources_sha256": rv.projection_source_hashes(),
             "capture_ticks": [tick],
             "seat_files_sha256": {seat_file.name: rt.sha256_file(seat_file)}}
    views_path = tmp_path / "views.json"
    views_path.write_text(json.dumps(views) + "\n")
    retained = {"capture_ticks": [tick]}
    for branch in ("control", "null_repeat"):
        path = tmp_path / branch / f"tick_{tick:08d}.msgpack"
        path.parent.mkdir()
        path.write_bytes(snapshots[tick])
        retained[branch] = {str(tick): {"path": str(path),
                                       "raw_sha256": timeline[1]["raw_sha256"],
                                       "canonical_sha256": timeline[1]["canonical_sha256"]}}
    pair = {"schema_version": 1, "passed": True, "null_equal_raw_bytes": True,
            "lineage": {"source": source["source"], "seed": 7,
                        "pair_id": "free-null", "branch_tick": branch_tick,
                        "branch_snapshot_sha256": timeline[0]["raw_sha256"],
                        "schedule_sha256": hashlib.sha256(
                            json.dumps([], sort_keys=True).encode()).hexdigest(),
                        "source_replay": {"kind": "verified_start_snapshot",
                                          "report_sha256": rt.sha256_file(source_path),
                                          "condition": "free", "branch_tick": branch_tick,
                                          "branch_raw_sha256": timeline[0]["raw_sha256"],
                                          "branch_canonical_sha256":
                                          timeline[0]["canonical_sha256"]}},
            "null": {"control": timeline, "repeat": timeline},
            "retained_null_snapshots": retained}
    pair_path = tmp_path / "pair.json"
    pair_path.write_text(json.dumps(pair) + "\n")
    return {"pair_report": pair_path, "source_report": source_path,
            "view_report": views_path, "trace": trace,
            "seat_messages": seat_file, "seat": 0, "tick": tick}


def test_p6_null_frame_gate_requires_source_identical_no_command_tail(tmp_path):
    inputs = _null_frame_fixture(tmp_path)
    checked = nf.check_inputs(**inputs)
    assert checked["pair_id"] == "free-null"
    assert checked["snapshots"]["control"].read_bytes() == \
        checked["snapshots"]["null_repeat"].read_bytes()
    pair = json.loads(inputs["pair_report"].read_text())
    pair["null"]["repeat"][1]["canonical_sha256"] = "0" * 64
    inputs["pair_report"].write_text(json.dumps(pair) + "\n")
    with pytest.raises(nf.NullFrameError, match="source continuation differs"):
        nf.check_inputs(**inputs)

    altered = _null_frame_fixture(tmp_path / "schedule")
    pair = json.loads(altered["pair_report"].read_text())
    pair["lineage"]["schedule_sha256"] = "0" * 64
    altered["pair_report"].write_text(json.dumps(pair) + "\n")
    with pytest.raises(nf.NullFrameError, match="null schedule is not empty"):
        nf.check_inputs(**altered)

    altered = _null_frame_fixture(tmp_path / "snapshot")
    pair = json.loads(altered["pair_report"].read_text())
    Path(pair["retained_null_snapshots"]["null_repeat"]["4"]["path"]).write_bytes(b"changed")
    with pytest.raises(nf.NullFrameError, match="retained snapshot differs"):
        nf.check_inputs(**altered)

    altered = _null_frame_fixture(tmp_path / "command", command_at_branch=True)
    with pytest.raises(nf.NullFrameError, match="command lands in the fork interval"):
        nf.check_inputs(**altered)
    altered = _null_frame_fixture(tmp_path / "seat")
    altered["seat_messages"].write_bytes(altered["seat_messages"].read_bytes() + b"\n")
    with pytest.raises(nf.NullFrameError, match="filtered seat file"):
        nf.check_inputs(**altered)


# --------------------------------------------------------------------------- #
# Sim tests
# --------------------------------------------------------------------------- #
def _run(tmp_path, *, tag, config="fog_r60_1x", seed=1, max_steps=40, architecture="per-agent",
         policy="heuristic-mem", extra_args=()):
    trace = tmp_path / f"trace_{tag}.jsonl"
    argv = [
        "llm_agent.py", "--provider", "fake", "--model", "openai.gpt-5.6-fake",
        "--config", config, "--seed", str(seed),
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", architecture, "--fake-policy", policy,
        "--max-steps", str(max_steps), "--step-log", str(trace),
        "--run-id", f"replay/{tag}/seed-{seed}", *extra_args,
    ]
    if architecture == "per-agent":
        argv.append("--per-agent-serial")
    out = io.StringIO()
    with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out):
        llm_agent.main()
    log = tmp_path / f"log_{tag}.txt"
    log.write_text(out.getvalue())
    result = rs.read_result(log)
    assert result is not None, out.getvalue()[-3000:]
    return trace, log, result


def _replay(trace, log=None):
    session = rs.load_session(trace, result=log)
    return rs.replay_session(session, log=lambda *a: None)


def _passed(report):
    assert report["passed"], json.dumps(report, indent=1)[:4000]
    return report


SEAT = ("--human-seat", "0", "--seat-bot", "heuristic-comms", "--seat-auto-wait", "off",
        "--seat-pace-tps", "0")
COMMS = ("--messaging", "on", "--assigned-latency-ticks", "16",
         "--scripted-seat", "1:heuristic-comms")


@pytest.fixture(scope="module")
def seat_session(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("seat")
    trace, log, result = _run(tmp, tag="seat", extra_args=(*COMMS, *SEAT))
    return trace, log, result


@requires_sim
def test_a_seat_bot_session_replays(seat_session):
    trace, log, result = seat_session
    # The runner recorded where it stopped (on by default with a seat).
    assert result["final_snapshot"]["tick"] == result["survival_ticks"]
    report = _passed(_replay(trace, log))
    assert report["seat_commands"] > 0 and report["commands"] > report["seat_commands"]
    assert report["references"] == ["snapshot"]
    assert report["end"] == {"kind": "stopped", "tick": result["survival_ticks"]}
    # The trace alone carries the reference (the final_state row).
    assert _passed(_replay(trace))["references"] == ["snapshot"]


@requires_sim
def test_p6_timeline_repeats_each_snapshotable_tick(tmp_path):
    from openreward.sim_manager import _find_thaw_sim_binary

    trace, log, _ = _run(tmp_path, tag="p6_short", max_steps=3,
                         extra_args=("--final-snapshot", "on"))
    binary = Path(_find_thaw_sim_binary())
    session = rs.load_session(trace, result=log)
    report = rt.reproduce(session, sim_binary=binary,
                          source_sim_sha256=rt.sha256_file(binary),
                          source_runner_commit="free-fixture-commit",
                          capture_ticks={1, 3}, snapshot_dir=tmp_path / "snapshots")
    assert report["passed"], json.dumps(report, indent=2)[:4000]
    assert report["timeline_equal"]
    assert report["source"]["named_streams"]
    assert [row["tick"] for row in report["timeline"]] == list(
        range(report["timeline"][0]["tick"], report["timeline"][-1]["tick"] + 1))
    assert report["capture_ticks"] == [1, 3]
    assert (tmp_path / "snapshots" / "tick_00000003.msgpack").is_file()
    canonical = tmp_path / "snapshots" / "tick_00000003.canonical.msgpack"
    assert rt.sha256_file(canonical) == report["timeline"][2]["canonical_sha256"]


@requires_sim
def test_p6_snapshot_null_pair_and_note_intervention(tmp_path):
    from openreward.sim_manager import SimManager, _find_thaw_sim_binary
    from openreward.zmq_bridge import ZmqBridge
    from tools.engine.snapshot import take_snapshot

    config, seed = "fog_r60_1x", 7
    manager = SimManager(config, tick_rate=60, realtime=False, seed=seed,
                         synchronous=True)
    manager.start()
    bridge = ZmqBridge(manager.ports)
    try:
        bridge.register_all(manager.agent_count)
        for _ in range(3):
            assert bridge.request_advance_ticks(1)["status"] == "ok"
            bridge.wait_for_requested_tick()
        tick, branch = take_snapshot(bridge)
        assert tick == 3
    finally:
        bridge.close()
        manager.stop()

    def note(text, tick):
        return {"SendMessage": {"message": {
            "sender": 0, "tick": tick, "payload": {"Note": {"text": text}}},
            "target": {"Agent": 1}}}

    schedule = [cp.Dispatch(4, 1, note("baseline", 4))]
    snapshot_path = tmp_path / "branch.msgpack"
    snapshot_path.write_bytes(branch)
    action_log = tmp_path / "actions.jsonl"
    action_log.write_text("".join(json.dumps({
        "agent_id": agent, "dispatch_tick": dispatch_tick, "payload": payload,
    }) + "\n" for dispatch_tick, agent, payload in (
        (1, 1, note("before branch", 1)),
        (schedule[0].tick, schedule[0].agent_id, schedule[0].payload),
        (8, 1, note("after interval", 8)),
    )))
    binary = Path(_find_thaw_sim_binary())
    wire_dispatches = {}
    original_send_action = ZmqBridge.send_action

    def record_send_action(transport, agent_id, payload):
        wire_dispatches.setdefault(transport, []).append(agent_id)
        return original_send_action(transport, agent_id, payload)

    with mock.patch.object(ZmqBridge, "send_action", record_send_action):
        report = ca.run_recorded_counterfactual(
            snapshot_path=snapshot_path, action_log=action_log,
            config=config, seed=seed, tick_rate=60, end_tick=8, sim_binary=binary,
            source={"fixture": "free-no-model", "seed": seed,
                    "config": config, "tick_rate": 60, "clock_mode": "paused",
                    "config_sha256": rs._config_sha256(config),
                    "sim_binary": {"sha256": rt.sha256_file(binary)}},
            controller_version="fixed-wire-v1",
            pair_id="p6-free-note-7", intervention_tick=4,
            command=ca.SendNote(sender=0, target=1, text="intervention"))
    assert list(wire_dispatches.values()) == [[1], [1], [0, 1]]
    assert report["passed"], json.dumps(report, indent=2)[:3000]
    assert report["null_equal_raw_bytes"]
    assert report["first_intervention_difference_tick"] == 5
    assert report["unrelated_streams_equal"]
    assert report["lineage"]["branch_tick"] == 3
    assert report["lineage"]["source_replay"] == {
        "kind": "free_fixture", "report": None,
        "continuation": "caller_schedule_only"}
    assert not report["historical_continuation_verified"]
    assert all(not row["historical_continuation_verified"]
               for row in report["branch_lineage"].values())
    assert report["lineage"]["intervention"]["dispatch"]["payload"] == note(
        "intervention", 4)
    assert report["null"]["control"] == report["null"]["repeat"]
    assert all(report["lineage_checks"].values())
    assert {item["branch_id"] for item in report["branch_lineage"].values()} == {
        "p6-free-note-7:control", "p6-free-note-7:null_repeat",
        "p6-free-note-7:intervention"}
    assert {item["branch_snapshot_sha256"] for item in
            report["branch_lineage"].values()} == {report["lineage"]["branch_snapshot_sha256"]}
    assert {item["sim_binary_sha256"] for item in
            report["branch_lineage"].values()} == {report["lineage"]["sim_binary_sha256"]}
    assert report["branch_lineage"]["control"]["intervention"] is None
    assert report["branch_lineage"]["null_repeat"]["intervention"] is None
    assert report["branch_lineage"]["intervention"]["intervention"]["dispatch"]["tick"] == 4


@pytest.fixture(scope="module")
def modern_move_source():
    from openreward.sim_manager import SimManager, _find_thaw_sim_binary
    from openreward.zmq_bridge import ZmqBridge
    from tools.engine.snapshot import take_snapshot

    config, seed, branch_tick = "pixel_generated_full_24", 6055849967912820470, 20
    manager = SimManager(config, tick_rate=2, realtime=False, seed=seed,
                         synchronous=True)
    manager.start()
    bridge = ZmqBridge(manager.ports)
    try:
        bridge.register_all(manager.agent_count)
        zones = bridge.request_info()["episode"]["zones"]
        assert any(zone["position"] == {"x": 0.0, "y": -90.0} for zone in zones)
        for _ in range(branch_tick):
            assert bridge.request_advance_ticks(1)["status"] == "ok"
            bridge.wait_for_requested_tick()
        tick, snapshot = take_snapshot(bridge)
        assert tick == branch_tick
    finally:
        bridge.close()
        manager.stop()

    binary = Path(_find_thaw_sim_binary())
    source = {"fixture": "free-no-model", "config": config, "seed": seed,
              "tick_rate": 2, "clock_mode": "paused",
              "config_sha256": rs._config_sha256(config),
              "sim_binary": {"sha256": rt.sha256_file(binary)}}
    return config, seed, snapshot, binary, source


@requires_sim
def test_modern_move_fork_changes_only_its_filtered_seat_after_dispatch(modern_move_source):
    config, seed, snapshot, binary, source = modern_move_source
    report = ca.run_counterfactual(ca.ForkRequest(
        config=config, seed=seed, tick_rate=2, snapshot=snapshot,
        schedule=(), end_tick=23, sim_binary=binary,
        source=source,
        controller_version="fixed-wire-v1", pair_id="modern-move-20",
        intervention_tick=21, command=ca.Move(agent_id=0, x=0.0, y=-90.0),
        compare_seat=0))
    assert report["passed"] and report["null_equal_raw_bytes"]
    assert report["null"]["control"] == report["null"]["repeat"]
    assert all(report["lineage_checks"].values())
    assert report["first_intervention_difference_tick"] == 22
    comparison = report["seat_comparison"]
    assert comparison["seat"] == 0 and comparison["first_difference_tick"] == 22
    views = comparison["views"]
    assert views["control"] == views["null_repeat"]
    assert views["control"][0] == views["intervention"][0]
    assert views["control"][1]["obs"]["agent"]["last_action_outcome"] != \
        views["intervention"][1]["obs"]["agent"]["last_action_outcome"]
    outcome = views["intervention"][1]["obs"]["agent"]["last_action_outcome"]
    assert outcome["action_submitted"]["action_type"] == "move"
    assert outcome["result"] in ("pending", "started", "success")
    assert views["control"][-1]["obs"]["agent"]["location"] != \
        views["intervention"][-1]["obs"]["agent"]["location"]
    assert views["intervention"][-1]["obs"]["agent"]["location"]["kind"] == "on_route"
    assert report["lineage"]["intervention"]["label"] == "move"
    assert "perception" not in report["lineage"]["intervention"]["unrelated_streams"]
    assert report["lineage"]["intervention"]["dispatch"]["payload"] == {
        "Move": {"target": {"x": 0.0, "y": -90.0}}}
    assert all(row["obs"]["agent"]["id"] == 0 and "routes" not in row["obs"]
               for branch in views.values() for row in branch)


@pytest.fixture(scope="module")
def modern_gather_source():
    from openreward.python_api import ThawMultiSeat
    from openreward.sim_manager import _find_thaw_sim_binary

    config = toml.load(_ROOT / "episodes/level0_1x.toml")
    config["max_ticks"] = 10
    config["agents"]["spawn_zone"] = 1
    config["params"]["gather_duration"] = 2
    config["resources"] = [config["resources"][0]]
    config["resources"][0]["regen_rate"] = 0.0
    name = f"zz_test_gather_fork_{uuid.uuid4().hex}"
    path = _ROOT / "episodes" / f"{name}.toml"
    path.write_text(toml.dumps(config))
    seed = 42
    try:
        with ThawMultiSeat() as env:
            initial = env.reset(name, seed=seed)
            node = initial.observations[0]["available_actions"]["can_gather"][0]["node_id"]
            tick = initial.tick
            snapshot = env.save_snapshot().data
            rate = env.clock_parameters["tick_rate_hz"]

        binary = Path(_find_thaw_sim_binary())
        source = {"fixture": "free-no-model", "config": name, "seed": seed,
                  "tick_rate": rate, "clock_mode": "paused",
                  "config_sha256": rs._config_sha256(name),
                  "sim_binary": {"sha256": rt.sha256_file(binary)}}
        yield name, seed, rate, tick, snapshot, node, binary, source
    finally:
        path.unlink(missing_ok=True)


@requires_sim
def test_modern_gather_fork_changes_own_inventory_after_harvest(modern_gather_source):
    config, seed, rate, tick, snapshot, node, binary, source = modern_gather_source
    report = ca.run_counterfactual(ca.ForkRequest(
        config=config, seed=seed, tick_rate=rate, snapshot=snapshot,
        schedule=(), end_tick=tick + 5, sim_binary=binary,
        source=source, controller_version="fixed-wire-v1",
        pair_id="modern-gather", intervention_tick=tick,
        command=ca.Gather(agent_id=0, node_id=node), compare_seat=0))
    assert report["passed"] and report["null_equal_raw_bytes"]
    assert report["null"]["control"] == report["null"]["repeat"]
    assert all(report["lineage_checks"].values())
    assert report["first_intervention_difference_tick"] == tick + 1
    views = report["seat_comparison"]["views"]
    assert views["control"] == views["null_repeat"]
    assert views["control"][0]["tick"] == tick + 1
    assert views["intervention"][0]["obs"]["agent"]["last_action_outcome"][
        "action_submitted"]["action_type"] == "gather"
    assert all(slot["item"] is None for slot in views["control"][-1]["obs"]
               ["agent"]["inventory"])
    assert any(slot["item"] == "GeothermalOre" for slot in
               views["intervention"][-1]["obs"]["agent"]["inventory"])
    assert views["intervention"][-1]["obs"]["agent"][
        "last_action_outcome"]["result"] == "success"
    assert report["lineage"]["intervention"]["dispatch"]["payload"] == {
        "Gather": {"resource_node": node}}
    assert report["lineage"]["intervention"]["unrelated_streams"] == [
        "corruption"]


@requires_sim
def test_modern_move_pair_retains_exact_branch_snapshots(modern_move_source, tmp_path):
    config, seed, snapshot, binary, source = modern_move_source
    report = cp.run_pair(
        config=config, seed=seed, tick_rate=2, snapshot=snapshot,
        schedule=[], end_tick=23, sim_binary=binary, source=source,
        controller_version="fixed-wire-v1", pair_id="modern-move-retained",
        intervention=cp.Intervention(
            cp.Dispatch(21, 0, {"Move": {"target": {"x": 0.0, "y": -90.0}}}),
            "move_to_zone_5", ("fauna", "corruption", "disasters", "telemetry")),
        compare_seat=0, snapshot_dir=tmp_path / "branches",
        capture_ticks={20, 21, 22, 23})
    assert report["passed"] and report["null_equal_raw_bytes"]
    retained = report["retained_null_snapshots"]
    for tick in (20, 21, 22, 23):
        control = Path(retained["control"][str(tick)]["path"]).read_bytes()
        repeat = Path(retained["null_repeat"][str(tick)]["path"]).read_bytes()
        assert control == repeat
        changed = Path(retained["intervention"][str(tick)]["path"]).read_bytes()
        assert (control == changed) == (tick <= 21)


@requires_sim
@pytest.mark.skipif(not os.environ.get("THAW_VIEWER_BINARY"),
                    reason="set THAW_VIEWER_BINARY for the native null-frame gate")
def test_p6_free_no_command_tail_has_identical_restored_seat_frames(tmp_path):
    from openreward.sim_manager import _find_thaw_sim_binary

    trace, log, _ = _run(tmp_path, tag="p6_null_frame", seed=7, max_steps=4,
                         extra_args=(*COMMS, *SEAT, "--final-snapshot", "on"))
    session = rs.load_session(trace, result=log)
    branch_tick = max(command.tick for command in session.commands) + 1
    capture_tick = branch_tick + 1
    assert all(command.tick < branch_tick for command in session.commands)
    binary = Path(_find_thaw_sim_binary())
    replay_dir = tmp_path / "replay"
    assert rt.main([str(trace), "--result", str(log), "--sim-binary", str(binary),
                    "--source-sim-sha256", rt.sha256_file(binary),
                    "--source-runner-commit", "free-null-frame-fixture",
                    "--capture-ticks", f"{branch_tick},{capture_tick}",
                    "--out-dir", str(replay_dir)]) == 0
    source_path = replay_dir / "report.json"
    source = json.loads(source_path.read_text())
    assert source["passed"]
    views_dir = tmp_path / "views"
    assert rv.main(["--trace", str(trace), "--result", str(log),
                    "--source-report", str(source_path), "--sim-binary", str(binary),
                    "--seats", "0", "--ticks", str(capture_tick),
                    "--out-dir", str(views_dir)]) == 0
    raw = (replay_dir / "snapshots" / f"tick_{branch_tick:08d}.msgpack").read_bytes()
    pair = cp.run_pair(config=session.header["config"], seed=session.header["seed"],
                       tick_rate=session.header["tick_rate"], snapshot=raw,
                       schedule=[], end_tick=capture_tick, sim_binary=binary,
                       source=source["source"], controller_version="empty-tail-v1",
                       pair_id="p6-free-null-frame", source_replay_report=source_path,
                       snapshot_dir=tmp_path / "null_snapshots",
                       capture_ticks={capture_tick})
    assert pair["passed"] and pair["null_equal_raw_bytes"]
    pair_path = tmp_path / "pair.json"
    pair_path.write_text(json.dumps(pair, sort_keys=True) + "\n")
    frame = nf.render(pair_report=pair_path, source_report=source_path,
                      view_report=views_dir / "report.json", trace=trace,
                      seat_messages=views_dir / "seat_0.jsonl",
                      viewer_binary=Path(os.environ["THAW_VIEWER_BINARY"]),
                      seat=0, tick=capture_tick, size=(640, 480),
                      out_dir=tmp_path / "null_frames")
    assert frame["passed"] and frame["pixels_equal"]
    control = frame["captures"]["control"]
    repeat = frame["captures"]["null_repeat"]
    assert control["frame"]["pixel_sha256"] == repeat["frame"]["pixel_sha256"]
    assert control["seat_prefix_sha256"] == repeat["seat_prefix_sha256"]
    assert control["world"]["canonical_sha256"] == repeat["world"]["canonical_sha256"]
    assert not control["truth_overlays"] and not repeat["truth_overlays"]
    assert frame["source_report_sha256"] == rt.sha256_file(source_path)


@requires_sim
def test_p6_replayed_filtered_views_match_a_live_free_seat(tmp_path):
    from openreward.sim_manager import _find_thaw_sim_binary

    trace, log, _ = _run(tmp_path, tag="p6_view_bridge", max_steps=4,
                         extra_args=(*COMMS, *SEAT, "--final-snapshot", "on"))
    live_path = Path(str(trace) + ".seat_io.jsonl")
    assert live_path.is_file()
    live = [row["msg"] for row in map(json.loads, live_path.read_text().splitlines())
            if row.get("dir") == "out" and (row.get("msg") or {}).get("type") == "view"]
    ticks = list(dict.fromkeys(row["tick"] for row in live))[:4]
    assert len(ticks) == 4
    session = rs.load_session(trace, result=log)
    binary = Path(_find_thaw_sim_binary())
    source = rt.reproduce(session, sim_binary=binary,
                          source_sim_sha256=rt.sha256_file(binary),
                          source_runner_commit="free-fixture-commit")
    assert source["passed"]
    bridge = rv.derive(session, source_report=source, sim_binary=binary,
                       seat_ids={0, 1}, capture_ticks=set(ticks))
    assert bridge["passed"] and bridge["timeline_ticks_verified"] == len(source["timeline"])
    assert bridge["capture_ticks"] == sorted(ticks)
    assert bridge["seat_ids"] == [0, 1]
    assert bridge["messages"][0][0]["teammates"] == [
        {"agent_id": 1, "name": "Kepler", "kind": None}]
    assert bridge["messages"][1][0]["teammates"] == [
        {"agent_id": 0, "name": "Fourier", "kind": None}]
    assert bridge["projection_sources_sha256"] == {
        name: rt.sha256_file(rv.ROOT / name) for name in rv.PROJECTION_SOURCES
    }
    emitted = tmp_path / "derived_seats"
    emitted.mkdir()
    seat_hashes = rv.write_seat_files(bridge["messages"], emitted)
    assert set(seat_hashes) == {"seat_0.jsonl", "seat_1.jsonl"}
    assert all(seat_hashes[name] == rt.sha256_file(emitted / name)
               for name in seat_hashes)
    seat_zero = emitted / "seat_0.jsonl"
    seat_zero.write_bytes(seat_zero.read_bytes() + b"\n")
    assert rt.sha256_file(seat_zero) != seat_hashes["seat_0.jsonl"]
    assert all(set(row) == {"type", "seq", "tick", "obs"}
               for rows in bridge["messages"].values() for row in rows[1:])
    assert set(bridge["messages"][0][0]["episode"]) == {
        "zones", "routes", "outpost", "agent_count", "max_ticks", "perception_range",
        "inventory_slots", "max_energy", "bandwidth_budget", "scenario_goal_groups"}
    for generated in bridge["messages"][0][1:]:
        originals = [row for row in live if row["tick"] == generated["tick"]]
        assert originals and all(row["obs"] == generated["obs"] for row in originals)
    tampered = copy.deepcopy(source)
    tampered["source"]["artifacts"]["trace"]["sha256"] = "0" * 64
    with pytest.raises(rs.NotReplayable, match="source trace differs"):
        rv.check_source(session, tampered, binary, set(ticks))
    tampered = copy.deepcopy(source)
    tampered["source"]["artifacts"]["result"]["sha256"] = "0" * 64
    with pytest.raises(rs.NotReplayable, match="source result differs"):
        rv.check_source(session, tampered, binary, set(ticks))
    tampered = copy.deepcopy(source)
    tampered["source"]["clock_mode"] = "realtime"
    with pytest.raises(rs.NotReplayable, match="clock differs"):
        rv.check_source(session, tampered, binary, set(ticks))


@requires_sim
def test_a_model_run_beside_a_scripted_seat_replays(tmp_path):
    trace, log, result = _run(tmp_path, tag="model", max_steps=60,
                              extra_args=(*COMMS, "--final-snapshot", "on"))
    report = _passed(_replay(trace, log))
    assert report["commands"] > 20 and report["seat_commands"] == 0


@requires_sim
def test_without_final_snapshot_a_model_run_is_unchanged_and_has_no_reference(tmp_path):
    trace, log, result = _run(tmp_path, tag="plain", max_steps=20)
    assert "final_snapshot" not in result
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    assert not any("final_snapshot" in r for r in rows)
    report = _replay(trace, log)
    assert report["references"] == [] and not report["passed"]
    assert report["command_mismatch_count"] == 0


@requires_sim
def test_a_centralized_run_replays(tmp_path):
    trace, log, _ = _run(tmp_path, tag="central", architecture="centralized", max_steps=400,
                         policy="heuristic", extra_args=("--final-snapshot", "on"))
    report = _passed(_replay(trace, log))
    assert report["architecture"] == "centralized" and report["commands"] > 3


@requires_sim
def test_on_the_replay_clock_a_rows_tick_before_is_its_landing_tick(tmp_path):
    """W2: model rows carry only tick_before. On the replay clock a slow seat
    is charged its wall time, so its commands land after they were decided;
    its rows name the landing tick and must agree with tick_before, and the
    run must replay from the tick_before of every row."""
    trace, log, result = _run(tmp_path, tag="replay_clock", max_steps=30, extra_args=(
        "--latency-replay-rate", "20", "--scripted-seat", "1:heuristic-mem",
        "--human-seat", "0", "--seat-bot", "heuristic-mem", "--seat-bot-delay-ms", "150",
        "--seat-auto-wait", "off", "--seat-pace-tps", "0",
    ))
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    seat_commands = [r for r in rows if r.get("seat") == "human"
                     and r.get("action_name") in llm_agent.COMMAND_TOOLS and r.get("dispatched")]
    assert seat_commands
    assert any(r["land_tick"] > r["decided_tick"] for r in seat_commands)
    assert all(r["land_tick"] == r["tick_before"] for r in seat_commands)
    report = _passed(_replay(trace, log))
    assert report["clock_mode"] == "latency_replay" and report["landing_mismatch_count"] == 0


@requires_sim
def test_an_episode_that_ends_on_its_own_is_checked_on_the_score(tmp_path):
    trace, log, result = _run(tmp_path, tag="terminal", config="level0_12x", seed=3,
                              max_steps=0)
    assert "mode" in result and "final_snapshot" not in result
    report = _passed(_replay(trace, log))
    assert report["end"]["kind"] == "terminal"
    assert set(report["references"]) == {"score"}
    assert report["checks"]["survival_ticks"]["match"]


def _rewrite(trace, dest, change):
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    change(rows)
    dest.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return dest


def _seat_command_rows(rows):
    return [r for r in rows if r.get("seat") == "human" and r.get("dispatched")
            and r.get("action_name") in ("move_to", "gather")]


@requires_sim
def test_a_command_moved_by_one_tick_fails(seat_session, tmp_path):
    trace, log, _ = seat_session

    def later(rows):
        row = _seat_command_rows(rows)[1]
        for key in ("tick_before", "land_tick"):
            row[key] += 1
        row["decided_tick"] += 1
        row["tool_metadata"] = {**row["tool_metadata"],
                                "tick_before": row["tool_metadata"]["tick_before"] + 1}

    report = _replay(_rewrite(trace, tmp_path / "later.jsonl", later), log)
    assert not report["passed"]
    assert report["command_mismatch_count"] or report["failed_checks"]


@requires_sim
def test_a_changed_argument_fails(seat_session, tmp_path):
    trace, log, _ = seat_session

    def elsewhere(rows):
        row = next(r for r in _seat_command_rows(rows) if r["action_name"] == "move_to")
        args = json.loads(row["tool_args_json"])
        args["target_zone"] = 0 if args["target_zone"] != 0 else 1
        row["tool_args_json"] = json.dumps(args)

    report = _replay(_rewrite(trace, tmp_path / "elsewhere.jsonl", elsewhere))
    assert not report["passed"]


@requires_sim
def test_a_wrong_recorded_snapshot_fails(seat_session, tmp_path):
    trace, _, _ = seat_session

    def wrong(rows):
        row = next(r for r in rows if r.get("action_name") == "final_state")
        row["final_snapshot"] = {**row["final_snapshot"], "sha256": "0" * 64}

    report = _replay(_rewrite(trace, tmp_path / "wrong.jsonl", wrong))
    assert not report["passed"] and report["failed_checks"] == ["snapshot"]
    assert report["command_mismatch_count"] == 0


def _paid_traces():
    roots = [_ROOT / "rebuttal" / "runs"]
    if os.environ.get("THAW_REPLAY_RUNS_DIR"):
        roots.insert(0, Path(os.environ["THAW_REPLAY_RUNS_DIR"]))
    for root in roots:
        for trace in sorted(root.glob("reboot_*/*peragent*/traces/*.jsonl")):
            if rs._discover(trace, "logs", ".log") and trace.stat().st_size > 500_000:
                return trace
    return None


@requires_sim
@pytest.mark.skipif(_paid_traces() is None, reason="no recorded paid per-agent trace here")
def test_a_recorded_paid_trace_replays():
    report = _passed(_replay(_paid_traces()))
    assert set(report["references"]) & {"score", "metrics"}


def test_the_report_summary_names_every_check():
    report = {
        "passed": False, "trace": "t.jsonl", "config": "c", "seed": 1,
        "architecture": "per-agent", "clock_mode": "paused", "commands": 3,
        "seat_commands": 1, "landing_ticks": 2, "end": {"kind": "stopped", "tick": 9},
        "checks": {"snapshot": {"session": "a", "replay": "b", "match": False}},
        "references": ["snapshot"], "landing_mismatch_count": 0,
        "command_mismatch_count": 1, "command_mismatches": [{"step": 2}],
    }
    text = rs.summarize(copy.deepcopy(report))
    assert text.startswith("FAIL") and "snapshot: DIFFERS" in text and "mismatches: 1" in text


@requires_sim
def test_r2_api_threat_alert_intervention_uses_the_models_wire_form(tmp_path):
    from openreward.sim_manager import SimManager, _find_thaw_sim_binary
    from openreward.zmq_bridge import ZmqBridge
    from tools.engine.snapshot import take_snapshot

    config, seed = "foglev_1x", 5
    manager = SimManager(config, tick_rate=60, realtime=False, seed=seed,
                         synchronous=True)
    manager.start()
    bridge = ZmqBridge(manager.ports)
    try:
        bridge.register_all(manager.agent_count)
        for _ in range(3):
            assert bridge.request_advance_ticks(1)["status"] == "ok"
            bridge.wait_for_requested_tick()
        tick, branch = take_snapshot(bridge)
    finally:
        bridge.close()
        manager.stop()
    binary = Path(_find_thaw_sim_binary())
    command = ca.SendThreatAlert(sender=0, target=1, zone=0)
    report = ca.run_counterfactual(ca.ForkRequest(
        config=config, seed=seed, tick_rate=60, snapshot=branch, schedule=(),
        end_tick=tick + 3, sim_binary=binary,
        source={"fixture": "free-no-model", "seed": seed, "config": config,
                "tick_rate": 60, "clock_mode": "paused",
                "config_sha256": rs._config_sha256(config),
                "sim_binary": {"sha256": rt.sha256_file(binary)}},
        controller_version="fixed-wire-v1", pair_id="free-alert",
        intervention_tick=tick, command=command))
    assert report["passed"], json.dumps(report, indent=2)[:3000]
    intervention = report["lineage"]["intervention"]
    assert intervention["label"] == "send_threat_alert"
    assert intervention["dispatch"]["payload"] == {"SendMessage": {
        "message": {"sender": 0, "tick": tick, "payload": {
            "FaunaAlert": {"zone_id": 0, "fauna_type": "leviathan"}}},
        "target": {"Agent": 1}}}
    assert report["first_intervention_difference_tick"] == tick + 1
    with pytest.raises(ca.UnsupportedFork, match="does not exist"):
        ca.SendThreatAlert(sender=0, target=1, zone=99).wire_payload(3, config=config)
