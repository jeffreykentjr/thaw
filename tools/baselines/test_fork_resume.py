"""Fork and resume of a per-agent model team (docs/reboot/fork_resume.md).

The unit tests need nothing. The sim-backed tests run the real runner with
the fake provider (a deterministic scripted policy behind the real
MantleProvider, USD 0) on a short copy of foglev_1x with one early
leviathan, written to episodes/zz_test_fork_<id>.toml for the module and
removed afterwards. One source episode and a handful of branches serve every
assertion; the runs go side by side as subprocesses. They skip when no sim
binary is built.
"""

from __future__ import annotations

import concurrent.futures
import contextlib
import io
import json
import os
import pickle
import subprocess
import sys
import threading
import uuid
from pathlib import Path
from types import SimpleNamespace

import pytest
import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_HERE, _ROOT, _ROOT / "tools" / "experiments"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import fork_resume as fk  # noqa: E402
from agent_scheduler import (  # noqa: E402
    STOP_END_TICK,
    AgentScheduler,
    Decision,
    Next,
)


def _sim_binary_available() -> bool:
    try:
        from openreward import sim_manager

        sim_manager._find_thaw_sim_binary()
        return True
    except Exception:
        return False


requires_sim = pytest.mark.skipif(
    not _sim_binary_available(), reason="thaw-sim binary not built in this checkout")


# --------------------------------------------------------------------------- #
# The trigger
# --------------------------------------------------------------------------- #
def _lev(fid=7, zone=0):
    return {"fauna_id": fid, "fauna_type": "leviathan", "current_zone": zone,
            "position": {"x": 0.0, "y": 0.0}, "departs_in_ticks": 900}


def _obs(*fauna, messages=(), bandwidth=10):
    return {"visible_fauna": list(fauna), "messages": list(messages),
            "available_actions": {"can_send_message": {"bandwidth_remaining": bandwidth}}}


def test_trigger_fires_once_on_a_sole_first_sighting():
    trigger = fk.SoleSightingTrigger(3)
    assert trigger.update(10, {0: _obs(), 1: _obs(), 2: _obs()}) == []
    events = trigger.update(11, {0: _obs(), 1: _obs(_lev()), 2: _obs()})
    assert [(e["sighter"], e["teammates"], e["zone"], e["tick"]) for e in events] == [
        (1, [0, 2], 0, 11)]
    assert events[0]["sighter_bandwidth_remaining"] == 10
    # Still seen, by one or by more: the leviathan fired already.
    assert trigger.update(12, {0: _obs(), 1: _obs(_lev()), 2: _obs()}) == []
    assert trigger.update(13, {0: _obs(_lev()), 1: _obs(_lev()), 2: _obs()}) == []
    # A second leviathan is its own stay.
    assert [e["fauna_id"] for e in trigger.update(
        14, {0: _obs(), 1: _obs(), 2: _obs(_lev(fid=9, zone=3))})] == [9]


def test_trigger_never_fires_when_first_seen_by_two():
    trigger = fk.SoleSightingTrigger(3)
    assert trigger.update(5, {0: _obs(_lev()), 1: _obs(_lev()), 2: _obs()}) == []
    assert trigger.update(6, {0: _obs(), 1: _obs(_lev()), 2: _obs()}) == []


def test_partial_trigger_alerts_the_teammates_who_cannot_see_it():
    trigger = fk.SoleSightingTrigger(3, partial=True)
    events = trigger.update(5, {0: _obs(_lev()), 1: _obs(_lev()), 2: _obs()})
    assert [(e["trigger"], e["sighter"], e["seers"], e["teammates"]) for e in events] == [
        ("leviathan-partial-sighting", 0, [0, 1], [2])]
    assert trigger.update(6, {0: _obs(_lev()), 1: _obs(_lev()), 2: _obs()}) == []


def test_partial_trigger_never_fires_when_everyone_sees_it_first():
    trigger = fk.SoleSightingTrigger(3, partial=True)
    everyone = {0: _obs(_lev()), 1: _obs(_lev()), 2: _obs(_lev())}
    assert trigger.update(5, everyone) == []
    assert trigger.update(6, {0: _obs(_lev()), 1: _obs(), 2: _obs()}) == []


def test_trigger_counts_only_alerts_from_this_stay():
    alert = {"sender": 2, "tick": 3,
             "payload": {"FaunaAlert": {"zone_id": 0, "fauna_type": "leviathan"}}}
    trigger = fk.SoleSightingTrigger(3)
    # An alert about zone 0 delivered before this leviathan was seen (a past
    # stay's) does not block it.
    assert trigger.update(3, {0: _obs(messages=[alert]), 1: _obs(), 2: _obs()}) == []
    assert len(trigger.update(4, {0: _obs(_lev()), 1: _obs(), 2: _obs()})) == 1
    # The guard: an alert delivered on the first sighting tick blocks it.
    guarded = fk.SoleSightingTrigger(3)
    assert guarded.update(4, {0: _obs(_lev(), messages=[alert]), 1: _obs(),
                              2: _obs()}) == []
    # Ticks are seen once and in order.
    assert guarded.update(4, {0: _obs(_lev(fid=8)), 1: _obs(), 2: _obs()}) == []


# --------------------------------------------------------------------------- #
# Options
# --------------------------------------------------------------------------- #
def _args(**kw):
    base = dict(architecture="per-agent", provider="fake", messaging="on",
                checkpoint_dir=None, checkpoint_at_tick=None, fork_trigger=None,
                resume_checkpoint=None, end_tick=None, inject_alert=None,
                inject_alert_to=None, inject_alert_zone=None, inject_message=None,
                human_seat=None)
    base.update(kw)
    return SimpleNamespace(**base)


def test_fork_options_are_checked():
    assert fk.fork_options_error(_args()) is None
    assert "per-agent" in fk.fork_options_error(_args(architecture="centralized",
                                                      end_tick=5))
    assert "--checkpoint-dir" in fk.fork_options_error(_args(checkpoint_at_tick=[5]))
    assert "own" in fk.fork_options_error(_args(checkpoint_dir="d", fork_trigger="x",
                                                resume_checkpoint="c"))
    assert "--resume-checkpoint" in fk.fork_options_error(_args(inject_alert="trigger"))
    assert "messaging" in fk.fork_options_error(_args(resume_checkpoint="c",
                                                      inject_alert="trigger",
                                                      messaging="off"))
    assert "converse" in fk.fork_options_error(_args(provider="converse", end_tick=5))
    assert "sender" in fk.fork_options_error(_args(resume_checkpoint="c",
                                                   inject_message=['{"kind": "note"}']))
    assert fk.parse_message_spec('{"sender": 1, "kind": "note", "note": "hi"}')["to"] == "all"


def test_branch_options_must_match_the_source_instrument():
    saved = {"model": "m", "seed": 3, "step_log": "a", "mantle_context_budget": 40000,
             "mantle_reasoning_replay": "by_id"}
    args = SimpleNamespace(model="m", seed=3, step_log="b",
                           mantle_context_budget=30000,
                           mantle_reasoning_replay="none")
    assert fk.args_mismatch(saved, args) == {
        "mantle_context_budget": {"source": 40000, "branch": 30000}}


def test_world_details_cannot_change_across_a_fork():
    assert fk.args_mismatch({"seed":3},SimpleNamespace(seed=3)) == {}
    assert fk.args_mismatch({"seed":3},SimpleNamespace(seed=3,world_details=True)) == {
        "world_details":{"source":None,"branch":True}}
    assert fk.args_mismatch({"seed":3,"world_details":True},SimpleNamespace(seed=3)) == {
        "world_details":{"source":True,"branch":None}}


def test_world_geometry_cannot_change_across_a_fork():
    assert fk.args_mismatch({"seed": 3}, SimpleNamespace(seed=3, world_geometry=True)) == {
        "world_geometry": {"source": None, "branch": True}}
    assert fk.args_mismatch({"seed": 3, "world_geometry": True}, SimpleNamespace(seed=3)) == {
        "world_geometry": {"source": True, "branch": None}}


def test_model_economy_tools_cannot_change_across_a_fork():
    assert fk.args_mismatch({'seed': 3}, SimpleNamespace(seed=3, economy_tools=True)) == {
        'economy_tools': {'source': None, 'branch': True}}
    assert fk.args_mismatch({'seed': 3, 'economy_tools': True}, SimpleNamespace(seed=3)) == {
        'economy_tools': {'source': True, 'branch': None}}


def test_model_infrastructure_tools_cannot_change_across_a_fork():
    assert fk.args_mismatch({"seed":3},SimpleNamespace(seed=3,infrastructure_tools=True)) == {
        "infrastructure_tools":{"source":None,"branch":True}}
    assert fk.args_mismatch({"seed":3,"infrastructure_tools":True},SimpleNamespace(seed=3)) == {
        "infrastructure_tools":{"source":True,"branch":None}}


# --------------------------------------------------------------------------- #
# Saving the runner state
# --------------------------------------------------------------------------- #
class _OpenAIStyleClient:
    """Stands in for a live SDK client, which must never enter a checkpoint."""


_OpenAIStyleClient.__module__ = "openai._client"


class _Holder:
    def __init__(self, env):
        self.env = env
        self.lock = threading.Lock()
        self.rlock = threading.RLock()
        self.cond = threading.Condition()
        self.event = threading.Event()
        self.data = {"k": [1, 2, (3, 4)], "s": {5}}


def test_state_pickles_process_objects_as_references():
    env, bridge = object(), object()
    holder = _Holder(env)
    holder.event.set()
    holder.client = _OpenAIStyleClient()
    holder.bridge = bridge
    data = fk.dump_state({"h": holder, "again": holder},
                         {"env": env, "bridge": bridge}, dropped=[holder.client])
    new_env, new_bridge = object(), object()
    graph = fk.load_state(data, {"env": new_env, "bridge": new_bridge})
    restored = graph["h"]
    assert graph["again"] is restored
    assert restored.env is new_env and restored.bridge is new_bridge
    assert restored.client is None
    assert restored.data == {"k": [1, 2, (3, 4)], "s": {5}}
    assert restored.event.is_set()
    assert restored.lock.acquire(blocking=False)
    assert isinstance(restored.cond, type(threading.Condition()))


def test_state_refuses_live_clients_threads_and_lambdas():
    holder = _Holder(None)
    holder.client = _OpenAIStyleClient()
    with pytest.raises(fk.CheckpointError, match="openai._client"):
        fk.dump_state({"h": holder}, {})
    with pytest.raises(fk.CheckpointError, match="thread"):
        fk.dump_state({"t": threading.Thread(target=print)}, {})
    holder = _Holder(None)
    holder.callback = lambda: None
    with pytest.raises(fk.CheckpointError, match=r"state\['h'\]\.callback"):
        fk.dump_state({"h": holder}, {})


def test_runner_callables_and_fake_client_pickle():
    import llm_agent
    from fake_responses_client import FakeResponsesClient, RoundRobinPolicy

    sampler = llm_agent.make_injected_sampler([10.0, 20.0, 30.0], 4, stream=1)
    sampler()
    client = FakeResponsesClient(RoundRobinPolicy(2))
    client.responses.create(model="m", input=[{"role": "user", "content": "go"}],
                            tools=[])
    factory = llm_agent.FixedClientFactory(client)
    env = object()
    snap = llm_agent.StateSnapshotProvider(env, 1)
    data = fk.dump_state({"sampler": sampler, "factory": factory, "snap": snap},
                         {"env": env})
    new_env = object()
    graph = fk.load_state(data, {"env": new_env})
    assert [graph["sampler"]() for _ in range(5)] == [sampler() for _ in range(5)]
    restored = graph["factory"]()
    assert len(restored.calls) == 1
    restored.responses.create(model="m", input=[{"role": "user", "content": "go"}],
                              tools=[])
    assert len(restored.calls) == 2
    assert graph["snap"].env is new_env and graph["snap"].agent_id == 1


# --------------------------------------------------------------------------- #
# Injection
# --------------------------------------------------------------------------- #
def _stub_env(bandwidth=10):
    info = {"zones": [{"zone_id": z, "position": {"x": 10.0 * z, "y": 0.0}}
                      for z in range(4)]}
    obs = {a: _obs(bandwidth=bandwidth) for a in range(3)}
    bridge = SimpleNamespace(get_latest_observation=lambda a: obs[a])
    return SimpleNamespace(bridge=bridge, episode_info=info, _agent_count=3,
                           fauna=object(), corruption=None)


def test_trigger_alert_goes_to_each_teammate_as_a_models_threat():
    manifest = {"trigger_events": [{"trigger": fk.TRIGGER_LEVIATHAN_SOLE_SIGHTING,
                                    "sighter": 1, "teammates": [0, 2], "zone": 3}]}
    args = SimpleNamespace(inject_message=None, inject_alert="trigger",
                           inject_alert_to=None, inject_alert_zone=None)
    specs = fk.injection_specs(args, manifest)
    planned = fk.plan_injection(specs, env=_stub_env(), tick=40)
    assert [p["actions"] for p in planned] == [
        [{"SendMessage": {"message": {"sender": 1, "tick": 40, "payload": {
            "FaunaAlert": {"zone_id": 3, "fauna_type": "leviathan"}}},
            "target": {"Agent": target}}}]
        for target in (0, 2)]
    placebo = SimpleNamespace(inject_message=None, inject_alert="trigger",
                              inject_alert_to="all", inject_alert_zone=2)
    (one,) = fk.plan_injection(fk.injection_specs(placebo, manifest),
                               env=_stub_env(), tick=40)
    assert one["actions"][0]["SendMessage"]["target"] == "Broadcast"
    assert one["actions"][0]["SendMessage"]["message"]["payload"]["FaunaAlert"][
        "zone_id"] == 2


def test_injection_is_refused_before_sending_when_it_fails_the_tools_checks():
    manifest = {"trigger_events": [{"trigger": fk.TRIGGER_LEVIATHAN_SOLE_SIGHTING,
                                    "sighter": 1, "teammates": [0, 2], "zone": 3}]}
    args = SimpleNamespace(inject_message=None, inject_alert="trigger",
                           inject_alert_to=None, inject_alert_zone=None)
    # Two threats cost two units; one unit is left.
    with pytest.raises(fk.InjectionRefused, match="remain"):
        fk.plan_injection(fk.injection_specs(args, manifest), env=_stub_env(1), tick=40)
    with pytest.raises(fk.InjectionRefused, match="does not exist"):
        fk.plan_injection([{"sender": 0, "to": 1, "kind": "threat", "zone": 9,
                            "fauna_type": "leviathan"}], env=_stub_env(), tick=4)
    with pytest.raises(fk.InjectionRefused, match="leviathan-sole-sighting"):
        fk.injection_specs(args, {"trigger_events": []})


# --------------------------------------------------------------------------- #
# The scheduler hook
# --------------------------------------------------------------------------- #
class _Hooks:
    """A one-agent clock whose agent waits 10 ticks per decision."""

    def __init__(self, stop_at=None):
        self.tick = 0
        self.stop_at = stop_at
        self.seen = []

    def now(self):
        return self.tick

    def finished(self):
        return self.tick >= 100

    def advance(self, ticks):
        self.tick += ticks
        return ticks

    def decide(self, agent_ids, tick):
        return {a: Decision() for a in agent_ids}

    def land(self, tick, landings):
        return {l.agent_id: Next.wait_ticks(10) for l in landings}

    def in_flight(self, agent_id):
        return False

    def at_tick(self, now, scheduler):
        self.seen.append(now)
        assert scheduler.ready or scheduler.pending or scheduler.waiting
        return STOP_END_TICK if self.stop_at is not None and now >= self.stop_at else None


def test_scheduler_calls_at_tick_first_and_stops_on_its_answer():
    hooks = _Hooks(stop_at=25)
    assert AgentScheduler([0]).run(hooks) == STOP_END_TICK
    assert hooks.seen[0] == 0 and hooks.seen[-1] == 30
    free = _Hooks()
    assert AgentScheduler([0]).run(free) == "finished"


# --------------------------------------------------------------------------- #
# Sim-backed: one source, its branches
# --------------------------------------------------------------------------- #
SEED = 3
BRANCH_TICKS = 150


@pytest.fixture(scope="module")
def fork_config():
    cfg = toml.load(_ROOT / "episodes" / "foglev_1x.toml")
    cfg["max_ticks"] = 700
    cfg["fauna"]["schedule_draw"].update({"first_tick": 200, "last_tick": 300,
                                          "count": 1, "min_gap": 1,
                                          "departure_ticks": 300})
    name = f"zz_test_fork_{uuid.uuid4().hex[:8]}"
    path = _ROOT / "episodes" / f"{name}.toml"
    path.write_text("# Test fixture written by tools/baselines/test_fork_resume.py. "
                    "Do not commit.\n\n" + toml.dumps(cfg), encoding="utf-8")
    try:
        yield name
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.remove(path)


def _command(config, trace, run_id, extra):
    return [
        sys.executable, str(_HERE / "llm_agent.py"),
        "--provider", "fake", "--model", "openai.gpt-6-luna",
        "--config", config, "--seed", str(SEED),
        "--synchronous", "--no-realtime", "--sync-tool-mode", "nonblocking",
        "--architecture", "per-agent", "--fake-policy", "heuristic-rally-comms",
        "--messaging", "on", "--assigned-latency-ticks", "16",
        "--division-hint", "off", "--condition-header", "off",
        "--mantle-conversation-mode", "stateless", "--mantle-compaction-mode", "tokens",
        "--mantle-context-budget", "40000", "--wall-timeout", "600",
        "--mechanics-in-system-prompt", "--step-log", str(trace), "--run-id", run_id,
        *extra,
    ]


def _run(config, out: Path, tag: str, extra=()):
    from openreward import sim_manager

    binary, _ = sim_manager.select_thaw_sim_binary()
    env = dict(os.environ, THAW_SIM_BINARY=str(binary),
               THAW_METRICS_PATH=str(out / f"{tag}.bin"),
               THAW_SIM_EXTRA_ARGS=f"--fauna-log {out / f'{tag}.fauna.jsonl'}")
    trace = out / f"{tag}.jsonl"
    proc = subprocess.run(_command(config, trace, tag, list(extra)), cwd=_ROOT, env=env,
                          capture_output=True, text=True, timeout=900)
    import fork_readouts as fr

    return {"tag": tag, "returncode": proc.returncode, "output": proc.stdout + proc.stderr,
            "result": fr.parse_result(proc.stdout), "rows": fr.read_jsonl(trace),
            "records": fr.read_metrics(out / f"{tag}.bin"),
            "fauna": out / f"{tag}.fauna.jsonl"}


def _parallel(jobs):
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(jobs)) as pool:
        futures = {tag: pool.submit(fn) for tag, fn in jobs.items()}
        return {tag: f.result() for tag, f in futures.items()}


@pytest.fixture(scope="module")
def episode(fork_config, tmp_path_factory):
    out = tmp_path_factory.mktemp("fork")
    ck = out / "ck"
    first = _parallel({
        "plain": lambda: _run(fork_config, out, "plain"),
        "src": lambda: _run(fork_config, out, "src", [
            "--checkpoint-dir", str(ck), "--checkpoint-at-tick", "250",
            "--fork-trigger", "leviathan-sole-sighting"]),
    })
    src = first["src"]
    assert src["returncode"] == 0, src["output"][-3000:]
    points = fk.list_checkpoints(ck)
    trigger_points = [p for p in points if "leviathan-sole-sighting" in json.loads(
        (p / "manifest.json").read_text())["reasons"]]
    assert trigger_points, [p.name for p in points]
    point = trigger_points[0]
    manifest = json.loads((point / "manifest.json").read_text())
    end = str(manifest["tick"] + BRANCH_TICKS)
    resume = ["--resume-checkpoint", str(point)]
    notes = [json.dumps({"sender": manifest["trigger_events"][0]["sighter"],
                         "to": "all", "kind": "note", "note": "x" * 120})] * 4
    branches = _parallel({
        "null_full": lambda: _run(fork_config, out, "null_full", resume),
        "null_a": lambda: _run(fork_config, out, "null_a", resume + ["--end-tick", end]),
        "null_b": lambda: _run(fork_config, out, "null_b", resume + ["--end-tick", end]),
        "alert": lambda: _run(fork_config, out, "alert", resume + [
            "--end-tick", end, "--inject-alert", "trigger"]),
        "mismatch": lambda: _run(fork_config, out, "mismatch", resume + [
            "--end-tick", end, "--max-output-tokens", "700"]),
        "poor": lambda: _run(fork_config, out, "poor", resume + [
            "--end-tick", end] + [x for n in notes for x in ("--inject-message", n)]),
    })
    return {"out": out, "points": points, "point": point, "manifest": manifest,
            **first, **branches}


@requires_sim
def test_arming_checkpoints_leaves_the_episode_unchanged(episode):
    import fork_readouts as fr

    plain, src = episode["plain"], episode["src"]
    assert plain["result"]["outcome"] == src["result"]["outcome"]
    assert plain["result"]["survival_ticks"] == src["result"]["survival_ticks"]
    div, last = fr.first_metrics_divergence(plain["records"], src["records"], 0)
    assert div is None and last >= src["result"]["survival_ticks"] - 1
    idx, na, nb = fr.first_trace_divergence(
        plain["rows"], src["rows"], before_tick=src["result"]["survival_ticks"])
    assert idx is None and na == nb
    fork = src["result"]["fork"]
    assert fork["role"] == "source" and not fork["checkpoint_errors"]
    assert [c["reasons"] for c in fork["checkpoints"]][0] == ["tick"]


@requires_sim
def test_a_checkpoint_holds_the_world_and_the_runner(episode):
    manifest = episode["manifest"]
    event = manifest["trigger_events"][0]
    assert event["trigger"] == fk.TRIGGER_LEVIATHAN_SOLE_SIGHTING
    assert sorted(event["teammates"] + [event["sighter"]]) == [0, 1, 2]
    assert manifest["source"]["run_id"] == "src"
    assert manifest["args"]["mantle_context_budget"] == 40000
    checkpoint = fk.read_checkpoint(episode["point"])
    assert checkpoint.bridge_state["obs_buffers"]
    assert {int(o["tick"]) for o in checkpoint.bridge_state["obs_buffers"].values()} == {
        manifest["tick"]}
    tampered = episode["out"] / "tampered"
    import shutil

    shutil.copytree(episode["point"], tampered)
    (tampered / fk.RUNNER_STATE_NAME).write_bytes(b"x")
    with pytest.raises(fk.CheckpointError, match="manifest hash"):
        fk.read_checkpoint(tampered)


@requires_sim
def test_null_branches_continue_the_source_exactly(episode):
    import fork_readouts as fr

    manifest = episode["manifest"]
    src = episode["src"]
    source = {"records": src["records"],
              "rows_after": src["rows"][manifest["source_trace_lines"]:],
              "survival_ticks": src["result"]["survival_ticks"]}
    branches = [
        {"branch_id": tag, "arm": arm, "replicate": i, "records": episode[tag]["records"],
         "rows": episode[tag]["rows"], "result": episode[tag]["result"]}
        for i, (tag, arm) in enumerate((("null_full", "none"), ("null_a", "none"),
                                        ("null_b", "none"), ("alert", "true_alert")))]
    for branch in branches:
        assert branch["result"] is not None, episode[branch["branch_id"]]["output"][-3000:]
    check = fr.verify_fork_point(manifest=manifest, source=source, branches=branches,
                                 deterministic=True)
    assert check["passed"], check["failures"]
    full = episode["null_full"]["result"]
    assert full["outcome"] == src["result"]["outcome"]
    assert full["survival_ticks"] == src["result"]["survival_ticks"]
    assert full["total_reward"] == src["result"]["total_reward"]
    assert episode["null_a"]["result"]["outcome"] == "end_tick_reached"
    assert episode["null_a"]["result"]["survival_ticks"] == manifest["tick"] + BRANCH_TICKS
    assert all(entry["first_request_matches_source"]
               and all(v for v in entry["first_request_matches_source"].values())
               for entry in check["branches"] if entry["arm"] == "none")
    treated = [row["first_divergence_tick"] for row in check["treated_vs_null"]]
    assert treated and set(treated) == {manifest["tick"] + 1}


@requires_sim
def test_branch_spend_counts_only_its_own_calls(episode):
    import fork_readouts as fr

    result = episode["null_a"]["result"]
    totals = fr.branch_token_totals(episode["null_a"]["rows"],
                                    fr.restored_ids(episode["manifest"]))
    assert result["tokens_prompt"] == totals["prompt"] > 0
    assert result["tokens_completion"] == totals["completion"]
    accounting = result["fork"]["source_accounting"]
    assert sum(v["token_totals"]["tokens_prompt"] for v in accounting.values()) > 0
    header = episode["null_a"]["rows"][0]
    assert header["fork"]["role"] == "branch"
    assert header["fork"]["fork_tick"] == episode["manifest"]["tick"]


@requires_sim
def test_the_alert_reaches_the_teammates_and_not_the_senders_view(episode):
    manifest = episode["manifest"]
    event = manifest["trigger_events"][0]
    fork = episode["alert"]["result"]["fork"]
    assert [i["spec"]["to"] for i in fork["injected"]] == event["teammates"]
    assert all(i["kinds"] == ["threat"] for i in fork["injected"])
    hidden = fork["hidden_receipts"]
    assert sorted(r["delivered_to"][0] for r in hidden) == event["teammates"]
    assert all(r["status"] == "delivered" and r["agent"] == event["sighter"]
               for r in hidden)
    rows = [r for r in episode["alert"]["rows"] if r.get("record_type") == "step"]
    for teammate in event["teammates"]:
        keys = [k for r in rows if r.get("agent_id") == teammate
                for k in r.get("inbox_rendered") or []]
        assert [event["sighter"], manifest["tick"] + 1, 0] in keys
    for row in rows:
        if row.get("agent_id") != event["sighter"]:
            continue
        content = row.get("tool_result_content")
        if isinstance(content, str) and content.startswith("{"):
            assert all(s.get("kind") != "threat" or s.get("tick") != manifest["tick"] + 1
                       for s in json.loads(content).get("sent") or [])


@requires_sim
def test_a_branch_refuses_changed_options_and_an_unaffordable_injection(episode):
    mismatch = episode["mismatch"]
    assert mismatch["returncode"] != 0
    assert "max_output_tokens" in mismatch["output"]
    assert mismatch["result"] is None
    poor = episode["poor"]
    assert poor["returncode"] == fk.EXIT_INJECTION_REFUSED
    assert poor["result"]["outcome"] == "injection_refused"
    assert "remain" in poor["result"]["fork"]["error"]


def test_null_branch_requests_after_the_sighters_own_alert_are_not_compared():
    import fork_readouts as fro

    def step(agent, tick, sha, action="wait_for", dispatched=True):
        return {"record_type": "step", "agent_id": agent, "tick_before": tick,
                "decided_tick": tick, "input_sha256": sha, "model_response": True,
                "action_name": action, "dispatched": dispatched,
                "provider_response_id": f"{agent}-{tick}-{sha}"}

    manifest = {"tick": 100, "fork_id": "fork_t000100"}
    # The source's sighter waited; the branch's sighter alerted at the fork
    # tick, so its teammate decided at 101 on a state the source never had.
    source = {"records": {}, "rows_after": [step(2, 100, "s2"), step(0, 110, "a"),
                                            step(0, 120, "b", "move_to")]}
    branch = {"branch_id": "b", "arm": "none", "replicate": 0, "records": {}, "result": {},
              "rows": [step(2, 100, "s2x", "send_message"), step(0, 101, "c")]}
    out = fro.verify_fork_point(manifest=manifest, source=source, branches=[branch],
                                deterministic=False)
    matches = out["branches"][0]["first_request_matches_source"]
    assert matches == {"0": None, "2": False}
    assert out["failures"] == ["b: seat 2's first request differs from the source's"]
