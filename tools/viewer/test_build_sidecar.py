"""Tests for tools/viewer/build_sidecar.py and record_cell.py (UI-3).

The sidecar is built from the fog readouts' fixtures
(tools/experiments/fixtures/fog/): the LLM trace trace_r60.jsonl, the
scripted action log action_log_r60.jsonl and the metrics log that
test_fog_readouts.py expands from episode_tracks.json. The checks are the
ones UI-3's acceptance names: every receipt becomes a message row, every
inbox_rendered an inbox row, the uptake flags are message_uptake's, the
readout items add up to the report's counts, and llm_reasoning lands in
reasoning.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import build_sidecar as bs  # noqa: E402
import record_cell  # noqa: E402
import record_spectator as rs  # noqa: E402
from tools.experiments import test_fog_readouts as tfr  # noqa: E402

fr = bs.fr
FIXTURES = ROOT / "tools" / "experiments" / "fixtures" / "fog"
IDENTITY = {"run_id": "run-abc", "config_name": "fog_tiny_r60", "seed": 1,
            "spectate_every": 1}


def _rows(name):
    return [json.loads(line) for line in (FIXTURES / name).read_text().splitlines()
            if line.strip()]


def _fmap():
    return fr.fog_map(fr.load_config(FIXTURES / "fog_tiny_r60.toml"))


def _build(rows, source, **kw):
    return bs.build(rows=rows, source=source, identity=IDENTITY, fmap=_fmap(),
                    records=tfr._records(), **kw)


def _kind(sidecar, kind):
    return [r for r in sidecar if r["kind"] == kind]


@pytest.fixture(params=[("trace_r60.jsonl", "trace"), ("action_log_r60.jsonl", "action_log"),
                        ("trace_r60_power.jsonl", "trace")])
def case(request):
    name, source = request.param
    rows = _rows(name)
    return rows, source, _build(rows, source)


def test_header_carries_the_identity_and_comes_first(case):
    _, source, sidecar = case
    header = sidecar[0]
    assert header["kind"] == "header"
    assert (header["run_id"], header["config"], header["seed"]) == ("run-abc", "fog_tiny_r60", 1)
    assert header["schema"] == bs.SCHEMA
    assert header["source"] == source
    assert header["perception_range"] == 60.0
    assert all(r["kind"] != "header" for r in sidecar[1:])
    ticks = [r["tick"] for r in sidecar[1:]]
    assert ticks == sorted(ticks)


def test_every_receipt_becomes_a_message_row(case):
    rows, _, sidecar = case
    receipts = [(r["agent_id"], rc) for r in rows if isinstance(r.get("agent_id"), int)
                and r["agent_id"] >= 0 for rc in fr.row_receipts(r)]
    messages = _kind(sidecar, "message")
    assert len(messages) == len(receipts) > 0
    got = sorted((m["agent"], m["tick"], m["status"], m["cost"]) for m in messages)
    want = sorted((a, rc["tick"], rc["status"], rc["cost"]) for a, rc in receipts)
    assert got == want


def test_every_inbox_render_becomes_an_inbox_row(case):
    rows, source, sidecar = case
    renders = [r for r in rows if isinstance(r.get("agent_id"), int) and r["agent_id"] >= 0
               and fr.row_render_keys(r)]
    inbox = _kind(sidecar, "inbox")
    assert len(inbox) == len(renders) > 0
    want = sorted(
        (r["agent_id"], fr.row_tick(r, source),
         [[k["from"], k["tick"], k["seq"]] for k in fr.row_render_keys(r)])
        for r in renders
    )
    got = sorted((e["agent"], e["tick"], e["keys"]) for e in inbox)
    assert got == want


def test_uptake_flags_equal_message_uptake(case):
    rows, source, sidecar = case
    up = fr.message_uptake(_fmap(), fr.events_from_rows(rows, source=source))
    uptake = _kind(sidecar, "uptake")
    assert len(uptake) == up["rendered"]
    for kind in fr.UPTAKE_KINDS:
        mine = [u for u in uptake if u["message_kind"] == kind]
        assert len(mine) == up[kind]["rendered"]
        assert sum(u["taken_up"] for u in mine) == up[kind]["taken_up"]


def test_readout_items_add_up_to_the_report(case):
    rows, source, sidecar = case
    report = fr.episode_fog_readout(_fmap(), tfr._records(),
                                    fr.events_from_rows(rows, source=source))
    readouts = _kind(sidecar, "readout")
    by_name = {name: [r for r in readouts if r["name"] == name]
               for name in ("dry_arrival", "sighting_to_gather", "duplicate_trip")}
    assert len(by_name["dry_arrival"]) == report["dry_arrivals"]["dry"]
    assert len(by_name["sighting_to_gather"]) == report["sighting_to_gather"]["n_gathered"]
    assert len(by_name["duplicate_trip"]) == report["duplicate_trips"]["duplicate_pairs"]
    counts = sidecar[0]["counts"]
    assert counts["dry_arrivals"] == report["dry_arrivals"]["dry"]
    assert counts["duplicate_trips"] == report["duplicate_trips"]["duplicate_pairs"]
    for r in readouts:
        assert r["span"][0] <= r["span"][1]
        assert r["tick"] == r["span"][0] or r["name"] == "dry_arrival"


def test_trace_rows_known_answer():
    sidecar = _build(_rows("trace_r60.jsonl"), "trace")
    dup = _kind(sidecar, "readout")
    assert {"kind": "readout", "name": "duplicate_trip", "zone": 1, "type": "CryoCrystal",
            "tick": 20, "span": [20, 110], "agents": [0, 1]} in dup
    wakes = _kind(sidecar, "wake")
    assert [(w["agent"], w["tick"], w["cut_ticks"], w["call"]) for w in wakes] == [
        (1, 180, 20, "wait_for"), (0, 290, 30, "advance_ticks"),
        (0, 422, 3, "wait_for"), (1, 590, 10, "wait_for"),
    ]
    # Control rows (wakes, the terminal row) are not decisions.
    decisions = _kind(sidecar, "decision")
    assert {d["action"] for d in decisions} == {"move_to", "send_message", "gather", "observe"}
    move = next(d for d in decisions if d["agent"] == 1 and d["tick"] == 410)
    assert move["args"] == {"target_route": 1}
    assert move["land_tick"] == 410 and move["latency_ticks"] == 0
    sight = next(m for m in _kind(sidecar, "message") if m["tick"] == 113 and m["seq"] == 0)
    assert sight["content"] == {"kind": "sighting", "zone": 1, "resource_type": "CryoCrystal"}
    assert sight["payload"]["note"] == "cryo here"
    assert sight["target"] == "Broadcast" and sight["delivered_to"] == [1]


def test_action_log_rows_known_answer():
    sidecar = _build(_rows("action_log_r60.jsonl"), "action_log")
    decisions = _kind(sidecar, "decision")
    # Every dispatch record (the rows with a step) is a decision; the send
    # row of step 1 is one too, as the controller dispatched it.
    assert len(decisions) == 11
    first = decisions[0]
    assert first["note"] == {"gather_type": "CryoCrystal"}
    (msg,) = _kind(sidecar, "message")
    assert (msg["agent"], msg["tick"], msg["seq"], msg["status"]) == (0, 12, 0, "delivered")
    assert msg["content"]["kind"] == "claim"
    assert sidecar[0]["power_modeled"] is False
    assert _kind(sidecar, "memory") == []


def test_reasoning_and_memory_from_the_trace():
    rows = _rows("trace_r60.jsonl")
    long_text = "because " * 100
    known = [{"node_id": 7, "zone": 1, "resource_type": "CryoCrystal", "quantity": 80.0,
              "last_seen_tick": 12, "source": "seen"}]
    for row in rows:
        if row.get("agent_id") == 0 and row.get("tick_before") == 10:
            row["llm_reasoning"] = long_text
            row["reasoning_summary"] = "go east"
            row["tokens_prompt"], row["tokens_completion"] = 100, 7
            row["inference_wall_ms"] = 12.5
            row["latency_advanced_ticks"] = 4
            row["known_nodes"], row["unseen_zones"] = [], [1, 2, 3, 4]
        if row.get("agent_id") == 0 and row.get("tick_before") in (112, 115):
            row["known_nodes"], row["unseen_zones"] = known, [2, 3, 4]
    sidecar = _build(rows, "trace")
    d = next(r for r in _kind(sidecar, "decision") if r["agent"] == 0 and r["tick"] == 10)
    assert d["reasoning"] == long_text[:bs.TEXT_LIMIT]
    assert len(d["reasoning"]) == 400
    assert d["reasoning_summary"] == "go east"
    assert d["tokens"] == {"prompt": 100, "completion": 7}
    assert d["wall_ms"] == 12.5
    # The latency replay advanced the clock 4 ticks before the command landed
    # on tick_before, so the call answered the observation at 6.
    assert (d["latency_ticks"], d["obs_tick"], d["land_tick"]) == (4, 6, 10)
    # Memory rows only when the rendered memory changes: 10, then 112 (115
    # repeats 112's).
    memory = _kind(sidecar, "memory")
    assert [(m["agent"], m["tick"]) for m in memory] == [(0, 10), (0, 112)]
    assert memory[1]["nodes"] == [{"node": 7, "zone": 1, "type": "CryoCrystal", "q": 80.0,
                                   "at": 12, "source": "seen"}]
    assert memory[1]["unseen_zones"] == [2, 3, 4]


def test_assigned_latency_spans_the_observation_to_the_landing():
    # As llm_agent.py writes a matched-cadence row: the clock is advanced by
    # the charge before the command is sent, so tick_before is where the
    # command landed and decided_tick the observation it answered. A wait
    # is charged nothing.
    rows = _rows("trace_r60.jsonl")
    for row in rows:
        if row.get("agent_id", -1) >= 0:
            row["assigned_latency_ticks"] = 32
            row["latency_advanced_ticks"] = 0
            wait = row.get("action_name") in ("observe", "wait_for", "advance_ticks")
            row["assigned_charge_ticks"] = 0 if wait else 32
            if isinstance(row.get("tick_before"), int):
                row["decided_tick"] = row["tick_before"] - row["assigned_charge_ticks"]
    decisions = _kind(_build(rows, "trace"), "decision")
    # The fixture starts at tick 10, before any charge could have been paid:
    # a decided_tick below 0 is not a tick, and the observation is floored.
    first = decisions[0]
    assert (first["action"], first["obs_tick"], first["land_tick"]) == ("move_to", 0, 10)
    later = [d for d in decisions if d["tick"] >= 32]
    assert len(later) > 5
    for d in later:
        assert d["tick"] == d["land_tick"]
        assert d["latency_ticks"] == d["land_tick"] - d["obs_tick"]
        assert d["latency_ticks"] == (0 if d["action"] == "observe" else 32)
    # Without decided_tick the charge is taken back from tick_before.
    for row in rows:
        row.pop("decided_tick", None)
    d = next(d for d in _kind(_build(rows, "trace"), "decision") if d["tick"] == 112)
    assert (d["obs_tick"], d["land_tick"], d["latency_ticks"]) == (80, 112, 32)


def test_bandwidth_rows_are_the_metrics_complement_at_every_tick():
    # UI-5: the bar reads these rows; at every tick of every scientist the
    # remaining budget they give is max minus the metrics log's
    # bandwidth_used.
    records = tfr._records()
    sidecar = _build(_rows("trace_r60.jsonl"), "trace")
    rows = _kind(sidecar, "bandwidth")
    cap = _fmap()["bandwidth"]["max"]
    assert rows and all(r["max"] == cap for r in rows)
    assert sidecar[0]["counts"]["bandwidth"] == len(rows)
    checked = 0
    for rec in records:
        for a in rec["per_agent"]:
            mine = [r for r in rows if r["agent"] == a["agent_id"] and r["tick"] <= rec["tick"]]
            assert mine, (a["agent_id"], rec["tick"])
            assert mine[-1]["remaining"] == cap - a["bandwidth_used"]
            checked += 1
    assert checked == sum(len(r["per_agent"]) for r in records)
    # Written only on a change: no two rows of a scientist in a row agree.
    for agent in {r["agent"] for r in rows}:
        values = [r["remaining"] for r in rows if r["agent"] == agent]
        assert all(a != b for a, b in zip(values, values[1:]))
    # Some budget was spent in the fixture, so the rows move.
    assert any(r["remaining"] < cap for r in rows)
    # Without a metrics log there are none.
    bare = bs.build(rows=_rows("trace_r60.jsonl"), source="trace", identity=IDENTITY,
                    fmap=_fmap())
    assert _kind(bare, "bandwidth") == []


def test_charged_latency_prefers_the_charge():
    assert bs.charged_latency({"assigned_charge_ticks": 0, "assigned_latency_ticks": 32}) == 0
    assert bs.charged_latency({"assigned_latency_ticks": 32, "latency_advanced_ticks": 0}) == 32
    assert bs.charged_latency({"latency_advanced_ticks": 7}) == 7
    assert bs.charged_latency({}) == 0


def test_without_a_config_there_are_no_readouts():
    sidecar = bs.build(rows=_rows("trace_r60.jsonl"), source="trace", identity=IDENTITY,
                       fmap=None)
    assert _kind(sidecar, "readout") == [] and _kind(sidecar, "uptake") == []
    assert len(_kind(sidecar, "message")) == 8


def test_truncate_is_recursive():
    assert bs.truncate({"a": ["x" * 500, 3]}, 4) == {"a": ["xxxx", 3]}


def _recording(path: Path, run_id="run-abc", config="fog_tiny_r60", seed=1):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as fh:
        rec = rs.Recorder(fh)
        rec.add({"kind": "header", "schema": 1, "config_name": config, "seed": seed,
                 "spectate_every": 4, "run_id": run_id, "episode": {}, "nodes": []})
        rec.add({"kind": "frame", "tick": 1, "agents": []})
    return path


def test_cli_builds_next_to_the_recording(tmp_path):
    recording = _recording(tmp_path / "x.thawrec")
    trace = tmp_path / "t.jsonl"
    trace.write_text((FIXTURES / "trace_r60.jsonl").read_text())
    assert bs.main(["--recording", str(recording), "--trace", str(trace),
                    "--episode-config", str(FIXTURES / "fog_tiny_r60.toml")]) == 0
    out = tmp_path / "x.sidecar.jsonl"
    assert bs.sidecar_path_for(recording) == out
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert rows[0]["run_id"] == "run-abc" and rows[0]["spectate_every"] == 4
    assert rows[0]["episode_config"].endswith("fog_tiny_r60.toml")
    # No metrics log: the readouts that need positions are absent, uptake is not.
    assert _kind(rows, "readout") == []
    assert len(_kind(rows, "uptake")) == 5


VIEWER_FIXTURE = ROOT / "thaw-viewer" / "tests" / "fixtures" / "sidecar_trace_r60.jsonl"


def viewer_fixture_text() -> str:
    """The sidecar thaw-viewer's sidecar.rs tests load: the trace fixture
    with the fixture metrics log, under a fixed identity."""
    identity = {"run_id": "fixture-run", "config_name": "fog_tiny_r60", "seed": 1,
                "spectate_every": 1}
    rows = bs.build(rows=_rows("trace_r60.jsonl"), source="trace", identity=identity,
                    fmap=_fmap(), records=tfr._records(), controller="fixture",
                    episode_config="fog_tiny_r60")
    return "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows)


def test_viewer_fixture_is_current():
    text = viewer_fixture_text()
    if os.environ.get("THAW_UPDATE_FIXTURES") == "1":
        VIEWER_FIXTURE.write_text(text)
    assert VIEWER_FIXTURE.read_text() == text, (
        f"{VIEWER_FIXTURE} is stale; rerun with THAW_UPDATE_FIXTURES=1 "
        "and run the thaw-viewer tests"
    )


def test_cli_needs_an_identity(tmp_path):
    with pytest.raises(SystemExit):
        bs.main(["--trace", str(FIXTURES / "trace_r60.jsonl"), "-o", str(tmp_path / "o")])


# --------------------------------------------------------------------------- #
# record_cell.py
# --------------------------------------------------------------------------- #
def test_record_cell_plan_only(tmp_path, capsys):
    assert record_cell.main(["--cell", "heuristic_mem_FOGR60_k16", "--seed", "1",
                             "--out-dir", str(tmp_path / "rec"), "--plan-only"]) == 0
    out = capsys.readouterr().out
    assert "cell: heuristic_mem_FOGR60_k16 seed 1 config fog_r60_1x" in out
    env = next(line for line in out.splitlines() if line.startswith("THAW_SIM_EXTRA_ARGS="))
    for part in ("--zmq-spectate", "tcp://127.0.0.1:{port}", "--spectate-every 1",
                 "--spectate-name fog_r60_1x"):
        assert part in env
    command = next(line for line in out.splitlines() if "heuristic_agent.py" in line)
    for part in ("--config fog_r60_1x", "--seed 1", "--action-interval-ticks 16",
                 "--fog-memory private", "--lane-assignment"):
        assert part in command
    slug = "heuristic_mem_FOGR60_k16_s1_a1"
    assert str(tmp_path / "rec" / "heuristic_mem_FOGR60_k16" / "actions" / f"{slug}.jsonl") in command
    assert f"recordings/{slug}.thawrec" in out
    assert f"recordings/{slug}.sidecar.jsonl" in out
    # A plan writes nothing.
    assert not (tmp_path / "rec").exists()


def test_record_cell_refuses_a_paid_provider(tmp_path):
    own = argparse.Namespace(out_dir=tmp_path, seed=1, spectate_every=1, idle_timeout=1.0,
                             no_sidecar=True)
    args = argparse.Namespace(llm_provider="mantle")
    cell = {"stratum": "llm", "condition_id": "luna_X", "config": "fog_r60_1x"}
    with pytest.raises(SystemExit, match="paid"):
        record_cell.record_cell(own, args, cell)


def test_record_cell_unknown_cell(tmp_path):
    with pytest.raises(SystemExit, match="no cell"):
        record_cell.main(["--cell", "nope_FOGR60_k16", "--seed", "1", "--out-dir",
                          str(tmp_path), "--family", "fog", "--plan-only"])


def _cell(controller="heuristic", cell_id="heuristic_L0_k16"):
    return {"stratum": "scripted", "condition_id": cell_id, "config": "fog_tiny_r60",
            "controller": controller, "cadence_arm": "k16", "family": "1x"}


def test_record_cell_skips_the_sidecar_without_controller_rows(tmp_path, capsys):
    # The plain heuristic outside the fog family writes no action log and no
    # trace: the recording stays and the sidecar is skipped with a reason.
    recording = _recording(tmp_path / "recordings" / "x.thawrec")
    sidecar = bs.sidecar_path_for(recording)
    paths = {k: tmp_path / k / "x.jsonl" for k in ("trace", "actions", "metrics")}
    out = record_cell.build_cell_sidecar(recording, sidecar, paths, _cell())
    assert out["sidecar"] is None
    assert "neither a trace nor an action log" in out["sidecar_skipped"]
    assert "heuristic_L0_k16" in out["sidecar_skipped"]
    err = capsys.readouterr().err
    assert "record_cell: no sidecar" in err and str(recording) in err
    assert not sidecar.exists()
    assert recording.is_file()


def test_record_cell_builds_the_sidecar_from_an_action_log(tmp_path):
    recording = _recording(tmp_path / "recordings" / "x.thawrec")
    sidecar = bs.sidecar_path_for(recording)
    actions = tmp_path / "actions" / "x.jsonl"
    actions.parent.mkdir()
    actions.write_text((FIXTURES / "action_log_r60.jsonl").read_text())
    paths = {"trace": tmp_path / "traces" / "x.jsonl", "actions": actions,
             "metrics": tmp_path / "metrics" / "x.bin"}
    cell = _cell("heuristic_comms", "heuristic_comms_FOGR60_k16")
    cell["config"] = str(FIXTURES / "fog_tiny_r60.toml")
    out = record_cell.build_cell_sidecar(recording, sidecar, paths, cell)
    assert out["sidecar"] == str(sidecar) and out["sidecar_rows"] > 1
    rows = [json.loads(line) for line in sidecar.read_text().splitlines()]
    assert rows[0]["source"] == "action_log" and rows[0]["run_id"] == "run-abc"


def test_record_cell_records_a_cell_without_controller_rows(tmp_path, monkeypatch, capsys):
    # The whole record_cell path for a plain heuristic cell, with the run
    # and the recorder stood in: it reports the recording and no sidecar
    # instead of failing in the sidecar builder.
    rlm = record_cell._rlm()

    def fake_record(endpoint, output, **_kw):
        _recording(Path(output))
        return argparse.Namespace(frames=1, identity={"run_id": "run-abc"})

    def fake_attempt(*, condition_dir, cell, seed, attempt, simulator, args):
        (condition_dir / "metrics").mkdir(parents=True, exist_ok=True)
        return {"termination_class": "terminal", "survival_fraction": 0.5}

    monkeypatch.setattr(record_cell.record_spectator, "record", fake_record)
    monkeypatch.setattr(rlm, "execute_attempt", fake_attempt)
    monkeypatch.setattr(rlm, "apply_sim_binary_flag", lambda args: None)
    monkeypatch.setattr(rlm, "resolve_simulator", lambda: Path("thaw-sim"))
    (tmp_path / "heuristic_L0_k16" / "recordings").mkdir(parents=True)
    own = argparse.Namespace(out_dir=tmp_path, seed=1, spectate_every=4, idle_timeout=1.0,
                             no_sidecar=False)
    args = argparse.Namespace(llm_provider=None)
    report = record_cell.record_cell(own, args, _cell())
    assert report["frames"] == 1
    assert report["sidecar"] is None
    assert "neither a trace nor an action log" in report["sidecar_skipped"]
    assert Path(report["recording"]).is_file()
    assert "record_cell: no sidecar" in capsys.readouterr().err


def test_spectate_args_keep_the_callers(monkeypatch):
    monkeypatch.setenv("THAW_SIM_EXTRA_ARGS", "--foo 1")
    assert record_cell.spectate_args(9, 4, "fog_r60_1x") == (
        "--foo 1 --zmq-spectate tcp://127.0.0.1:9 --spectate-every 4 "
        "--spectate-name fog_r60_1x")


def test_header_identity_of_a_recording(tmp_path):
    path = _recording(tmp_path / "y.thawrec", run_id="r9", seed=5)
    assert rs.header_identity(path) == {"run_id": "r9", "config_name": "fog_tiny_r60",
                                        "seed": 5, "spectate_every": 4}
