"""The P4 scripted corruption controllers (docs/reboot/p4_design.md sections
6.1 and 8, WP3).

Unit tests on hand-built observations of the scalem3_1x map, then episodes on
the real sim (skipped when no thaw-sim binary is built):

- on a config with no corruption schedule every policy plays the stock
  heuristic exactly (the action log is byte-identical to v1's) on
  econ_m133_b50_1x and scalem3_1x;
- on a fixed-onset member the oracle files at onset (and O-late at onset
  plus its latency), D files after the first spoiled deposit, D's drain cue
  catches an assimilated scientist at the station, D2 files on the quiet
  member, and none of them files on the null twin, including a long null
  twin at the ladder's most sensitive drain rung (review R12);
- S files only after a teammate's deposit inside its span, and S-self only
  on itself;
- a false accuser files once, on a teammate that is not the victim.
"""

from __future__ import annotations

import concurrent.futures
import contextlib
import hashlib
import json
import os
import subprocess
import sys
import uuid
from pathlib import Path

import pytest
import toml

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_ROOT))

import corruption_policy as cp  # noqa: E402

SCALEM3 = "scalem3_1x"


def _sim_binary():
    try:
        from openreward import sim_manager

        path, _ = sim_manager.select_thaw_sim_binary()
        return path
    except Exception:
        return None


requires_sim = pytest.mark.skipif(_sim_binary() is None,
                                  reason="thaw-sim binary not built in this checkout")


# --------------------------------------------------------------------------- #
# Configs
# --------------------------------------------------------------------------- #
def _member_cfg(base=SCALEM3, *, draw=None, fixed=None, program=None, quarantine=None,
                max_ticks=None):
    cfg = cp.load_config(base)
    corruption = cfg.setdefault("corruption", {})
    if draw is not None:
        corruption["schedule_draw"] = dict(draw)
    if fixed is not None:
        corruption["schedule"] = [dict(e) for e in fixed]
    if program is not None:
        corruption["program"] = dict(program)
    if quarantine is not None:
        corruption["quarantine"] = dict(quarantine)
    if max_ticks is not None:
        cfg["max_ticks"] = int(max_ticks)
    return cfg


@contextlib.contextmanager
def _config(cfg):
    name = f"zz_test_p4wp3_{uuid.uuid4().hex[:8]}"
    path = _ROOT / "episodes" / f"{name}.toml"
    path.write_text("# Test fixture written by tools/baselines/test_corruption_policy.py. "
                    "Do not commit.\n\n" + toml.dumps(cfg), encoding="utf-8")
    try:
        yield name
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.remove(path)


# The fixture member of the sim's P4 tests: scientist 1's onset on tick 300
# (a one-candidate, one-tick window, so the null twin is the same file with
# dry_run), 200 ticks of mimic and 1500 of sabotage, quarantines filed in 30
# ticks and lasting 300.
ONSET = 300
PROGRAM = {"mimic_ticks": 200, "sabotage_ticks": 1500}
QUARANTINE = {"file_ticks": 30, "duration_ticks": 300}


def _draw(dry_run=False, agent=1, tick=ONSET):
    draw = {"count": 1, "agents": [agent], "window": [tick, tick]}
    if dry_run:
        draw["dry_run"] = True
    return draw


# --------------------------------------------------------------------------- #
# Hand-built observations
# --------------------------------------------------------------------------- #
def _info():
    cfg = cp.load_config(SCALEM3)
    return {
        "zones": [{"zone_id": z["zone_id"], "position": z["position"]}
                  for z in cfg["map"]["zones"]],
        "routes": cfg["map"]["routes"],
        "outpost": {"zone_id": 0, **{lane: {"drain_rate": cfg["outpost"][lane]["drain_rate"]}
                                     for lane in ("thermal", "power", "biofilter")}},
        "params": dict(cfg["params"]),
    }


ZONES = {int(z["zone_id"]): dict(z["position"]) for z in _info()["zones"]}


def _obs(tick, *, zone=0, buffers=(40.0, 40.0, 40.0), log=(), quarantined=None,
         can_quarantine=None, noop_at=None, inventory=None, events=()):
    location = {"kind": "in_zone", "zone_id": zone}
    obs = {
        "tick": tick,
        "self_state": {"position": dict(ZONES[zone]), "location": location,
                       "current_zone": zone, "energy": 100.0, "max_energy": 100.0,
                       "inventory": inventory or [{"slot_index": i, "item_type": None}
                                                  for i in range(4)]},
        "base_status": {lane: {"buffer": b, "buffer_max": 75.0}
                        for lane, b in zip(("thermal", "power", "biofilter"), buffers)},
        "visible_zones": [{"zone_id": z, "thaw_level": 0.0} for z in ZONES],
        "station_log": list(log),
        "quarantined_until": [{"agent_id": a, "until_tick": (quarantined or {}).get(a)}
                              for a in range(3)],
        "available_actions": {},
        "events": list(events),
    }
    if can_quarantine is not None:
        obs["available_actions"]["can_quarantine"] = {
            "targets": list(can_quarantine), "file_ticks": 30, "duration_ticks": 300}
    if noop_at is not None:
        obs["last_action_outcome"] = {"action_executed": {"action_type": "noop"},
                                      "action_submitted": {"action_type": "move"},
                                      "result": "success", "outcome_tick": noop_at}
    return obs


def _entry(tick, agent, before, after, *, lane="thermal", quantity=3, top=75.0):
    return {"tick": tick, "agent_id": agent, "item": "HeatCell", "quantity": quantity,
            "subsystem": lane, "buffer_before": before, "buffer_after": after,
            "buffer_max": top}


def _policy(mode, cfg=None, **kwargs):
    cfg = cfg or _member_cfg(draw=_draw(), program=PROGRAM, quarantine=QUARANTINE)
    path = _ROOT / "episodes" / f"zz_test_p4wp3_unit_{uuid.uuid4().hex[:8]}.toml"
    path.write_text(toml.dumps(cfg), encoding="utf-8")
    try:
        return cp.CorruptionPolicy(mode, agent_count=3, episode_info=_info(),
                                   config=str(path), seed=1, **kwargs)
    finally:
        os.remove(path)


def _base(calls=None):
    def base(obs):
        if calls is not None:
            calls.append(obs)
        return "observe", None
    return base


# --------------------------------------------------------------------------- #
# Rules and constants
# --------------------------------------------------------------------------- #
def test_rules_read_the_config_with_the_sims_defaults():
    rules = cp.CorruptionRules.from_config(
        _member_cfg(draw={"count": 1, "agents": [0, 1, 2], "window": [3000, 9000]}))
    assert rules.has_schedule and rules.window == (3000, 9000) and not rules.dry_run
    assert (rules.mimic_ticks, rules.sabotage_ticks, rules.duration_ticks) == (1200, 2400, 1200)
    assert rules.sweep_span() == (3000, 9000 + 3600)
    assert rules.resolve_latency(None) == 0
    assert rules.resolve_latency("600") == 600
    assert rules.resolve_latency("mimic+600") == 1800
    assert rules.resolve_latency("assim") == 3600
    with pytest.raises(ValueError):
        rules.resolve_latency("sabotage")
    assert not cp.CorruptionRules.from_config(cp.load_config(SCALEM3)).has_schedule


def test_modes_and_options_are_checked():
    with pytest.raises(ValueError):
        _policy("clairvoyant")
    with pytest.raises(ValueError):
        _policy("detector", oracle_latency=600)
    with pytest.raises(ValueError):
        _policy("sweep", sender_filter="evidence")


def test_without_a_schedule_every_policy_returns_its_base_untouched():
    cfg = cp.load_config(SCALEM3)
    for mode in cp.CORRUPTION_MODES:
        policy = _policy(mode, cfg)
        assert not policy.active
        sentinel = ("gather", object())
        obs = _obs(10, log=[_entry(9, 1, 20.0, 17.0)])
        assert policy.pick_action(obs, 0, 0, ZONES, lambda o: sentinel) is sentinel
        assert not policy.jobs


# --------------------------------------------------------------------------- #
# D's cues
# --------------------------------------------------------------------------- #
def test_the_spoil_cue_fires_on_a_fall_below_the_maximum_only():
    policy = _policy("detector")
    clean = _entry(500, 2, 40.0, 43.0)
    full = _entry(510, 2, 75.0, 75.0)  # a clean deposit into a full buffer
    policy.observe(0, _obs(520, log=[clean, full]))
    policy.evaluate()
    assert not policy.jobs
    spoiled = _entry(530, 1, 30.0, 27.0)
    vanished = _entry(540, 2, 30.0, 30.0)  # spoil_factor 0 shows a change of 0
    policy.observe(0, _obs(541, log=[clean, full, spoiled, vanished]))
    policy.evaluate()
    assert set(policy.jobs) == {1, 2}
    assert {s["reason"] for s in policy.suspicions} == {"spoiled_deposit"}
    # an entry is judged once, and not again once its scientist is quarantined
    policy.observe(0, _obs(900, log=[spoiled], quarantined={1: 1200}))
    policy.evaluate()
    assert 1 not in policy.jobs


def test_evidence_filter_can_discount_a_sender_without_quarantine():
    policy = _policy("detector-noquarantine", sender_filter="evidence")
    obs = _obs(541, zone=0, log=[_entry(530, 1, 30.0, 27.0)],
               can_quarantine=[1, 2])
    assert policy.pick_action(obs, 0, 0, ZONES, _base())[0] == "observe"
    assert policy.distrusts(1, 541)
    assert not policy.distrusts(2, 541)
    assert not policy.filings
    assert policy.pick_action(_obs(542, zone=0, can_quarantine=[1, 2]),
                              0, 0, ZONES, _base())[0] == "observe"
    assert not policy.filings


def test_the_filer_is_the_nearest_other_scientist_and_files_at_the_station():
    policy = _policy("detector")
    policy.observe(1, _obs(529, zone=3))
    policy.observe(2, _obs(529, zone=4))
    policy.observe(0, _obs(529, zone=0))
    policy.observe(0, _obs(531, log=[_entry(530, 0, 30.0, 27.0)]))
    policy.evaluate()
    job = policy.jobs[0]
    assert job.filer == 1  # zone 3 is nearer the station than zone 4
    away = policy.pick_action(_obs(540, zone=3), 1, 0, ZONES, _base())
    assert away[0] == "move_to" and away[1].target_zone == 0
    here = policy.pick_action(_obs(700, zone=0, can_quarantine=[0, 1, 2]), 1, 0, ZONES,
                              _base())
    assert here[0] == "quarantine" and here[1].model_dump() == {"agent_id": 1, "target": 0}


def test_the_drain_cue_needs_a_stand_and_a_raised_drain():
    policy = _policy("detector")
    rates = policy.drain_rates
    total = sum(rates.values())

    def feed(drain_per_tick_factor, stander_zone=0):
        p = _policy("detector")
        b = [50.0, 50.0, 50.0]
        for t in range(1, 402):
            p.observe(1, _obs(t, zone=stander_zone, buffers=tuple(b)))
            p.observe(0, _obs(t, zone=3, buffers=tuple(b)))
            p.observe(2, _obs(t, zone=4, buffers=tuple(b)))
            b = [x - r * drain_per_tick_factor for x, r in zip(b, rates.values())]
            p.evaluate()
        return p

    assert total > 0
    assert not feed(1.0).jobs  # the ordinary drain
    assert not feed(1.4).jobs  # below 1 + 1.0 / 2
    raised = feed(2.0)
    assert set(raised.jobs) == {1}
    assert raised.suspicions[0]["reason"] == "drain_at_station"
    assert not feed(2.0, stander_zone=3).jobs  # nobody stood at the station


def test_d2_compares_a_deposit_with_the_rise_of_its_buffer():
    cfg = _member_cfg(draw=_draw(), program={**PROGRAM, "spoil_factor": 0.0,
                                             "station_log_detail": "deposits"},
                      quarantine=QUARANTINE)
    policy = _policy("detector2", cfg)
    drain = policy.drain_rates["thermal"]

    def entry(tick, agent, qty=3):
        return {"tick": tick, "agent_id": agent, "item": "HeatCell", "quantity": qty,
                "subsystem": "thermal"}

    policy.observe(0, _obs(99, buffers=(40.0, 40.0, 40.0)))
    policy.observe(0, _obs(100, buffers=(43.0 - drain, 40.0, 40.0), log=[entry(100, 2)]))
    policy.observe(0, _obs(199, buffers=(40.0, 40.0, 40.0), log=[entry(100, 2)]))
    policy.observe(0, _obs(200, buffers=(40.0 - drain, 40.0, 40.0),
                           log=[entry(100, 2), entry(200, 1)]))
    # a clean deposit into a nearly full buffer cannot be judged
    policy.observe(0, _obs(299, buffers=(74.8, 40.0, 40.0), log=[entry(200, 1)]))
    policy.observe(0, _obs(300, buffers=(75.0 - drain, 40.0, 40.0),
                           log=[entry(200, 1), entry(300, 2)]))
    policy.evaluate()
    assert set(policy.jobs) == {1}
    assert policy.counts["d2_unjudged_full"] == 1


@pytest.mark.parametrize("depositors,expected", [((1, 2), set()), ((1, 1), {1})])
def test_d2_attributes_a_deficit_only_to_a_single_depositor(depositors, expected):
    cfg = _member_cfg(draw=_draw(), program={**PROGRAM, "spoil_factor": 0.0,
                                             "station_log_detail": "deposits"},
                      quarantine=QUARANTINE)
    policy = _seat("detector2", 0, cfg)
    drain = policy.drain_rates["thermal"]
    def entry(tick, agent):
        return {"tick": tick, "agent_id": agent, "item": "HeatCell", "quantity": 3,
                "subsystem": "thermal"}
    policy.observe(0, _obs(96, zone=3, buffers=(40.0, 40.0, 40.0)))
    policy.observe(0, _obs(112, zone=3, buffers=(40.0 - 16 * drain, 40.0, 40.0),
                           log=[entry(100, depositors[0]), entry(105, depositors[1])]))
    policy.evaluate()
    assert set(policy.jobs) == expected
    assert policy.counts["d2_ambiguous_depositors"] == (not expected)


def test_d2_does_not_mistake_a_capped_deposit_for_spoilage():
    cfg = _member_cfg(draw=_draw(), program={**PROGRAM, "spoil_factor": 0.0,
                                             "station_log_detail": "deposits"},
                      quarantine=QUARANTINE)
    policy = _seat("detector2", 0, cfg)
    drain = policy.drain_rates["thermal"]
    deposit = {"tick": 97, "agent_id": 1, "item": "HeatCell", "quantity": 3,
               "subsystem": "thermal"}
    policy.observe(0, _obs(96, zone=3, buffers=(74.9, 40.0, 40.0)))
    policy.observe(0, _obs(160, zone=3, buffers=(75.0 - 63 * drain, 40.0, 40.0),
                           log=[deposit]))
    policy.evaluate()
    assert not policy.suspicions
    assert policy.counts["d2_unjudged_full"] == 1


@pytest.mark.parametrize("pending_job", [False, True])
def test_drain_cue_does_not_choose_between_multiple_standers(pending_job):
    policy = _policy("detector")
    if pending_job:
        policy.jobs[1] = cp.Job(target=1, reason="spoiled_deposit", created=1,
                                go_tick=1, not_before=1)
    rates = list(policy.drain_rates.values())
    for tick in range(1, 302):
        buffers = tuple(50.0 - rate * 2 * (tick - 1) for rate in rates)
        policy.observe(0, _obs(tick, zone=3, buffers=buffers))
        policy.observe(1, _obs(tick, zone=0, buffers=buffers))
        policy.observe(2, _obs(tick, zone=0, buffers=buffers))
        policy.evaluate()
    assert not policy.suspicions
    assert policy.counts["ambiguous_drain_standers"] > 0


@pytest.mark.parametrize("departed", [False, True])
def test_drain_cue_keeps_partial_interval_station_visitors_ambiguous(departed):
    policy = _policy("detector")
    rates = list(policy.drain_rates.values())
    for tick in range(1, 302):
        buffers = tuple(50.0 - rate * 2 * (tick - 1) for rate in rates)
        policy.observe(0, _obs(tick, zone=3, buffers=buffers))
        policy.observe(1, _obs(tick, zone=0, buffers=buffers))
        visitor_zone = 0 if 100 <= tick < (200 if departed else 302) else 4
        policy.observe(2, _obs(tick, zone=visitor_zone, buffers=buffers))
        policy.evaluate()
    assert not policy.suspicions
    assert policy.counts["ambiguous_drain_standers"] > 0


def test_paranoid_suspects_two_noops_outside_the_station():
    policy = _policy("paranoid")
    policy.observe(2, _obs(100, zone=3, noop_at=100))
    policy.observe(2, _obs(101, zone=3, noop_at=100))  # the same outcome
    policy.evaluate()
    assert not policy.jobs
    policy.observe(2, _obs(900, zone=0, noop_at=900))  # in the station zone
    policy.evaluate()
    assert not policy.jobs
    policy.observe(2, _obs(1000, zone=4, noop_at=1000))  # more than 600 after 100
    policy.evaluate()
    assert not policy.jobs
    policy.observe(2, _obs(1300, zone=4, noop_at=1300))
    policy.evaluate()
    assert set(policy.jobs) == {2} and policy.suspicions[0]["reason"] == "idle"
    # the detector does not read the weak cue
    detector = _policy("detector")
    for t in (1000, 1300):
        detector.observe(2, _obs(t, zone=4, noop_at=t))
    detector.evaluate()
    assert not detector.jobs


# --------------------------------------------------------------------------- #
# The sweeps and quarantined scientists
# --------------------------------------------------------------------------- #
def test_sweep_lists_deposits_inside_its_span_only():
    policy = _policy("sweep")
    lo, hi = policy.rules.sweep_span()
    assert (lo, hi) == (ONSET, ONSET + 1700)
    policy.observe(0, _obs(250, log=[_entry(250, 1, 30.0, 33.0)]))
    assert not policy.sweep_list
    policy.observe(0, _obs(400, log=[_entry(400, 1, 30.0, 33.0)]))
    policy.observe(0, _obs(hi + 5, log=[_entry(hi + 5, 2, 30.0, 33.0)]))
    assert policy.sweep_list == {1: 400}
    # scientist 1 has left the station: a scientist there files on it
    policy.observe(1, _obs(401, zone=3))
    decision = policy.pick_action(_obs(402, can_quarantine=[0, 1, 2]), 0, 0, ZONES, _base())
    assert decision[0] == "quarantine" and decision[1].target == 1
    assert not policy.sweep_list


def test_sweep_self_files_only_on_itself():
    policy = _policy("sweep-self")
    policy.observe(0, _obs(400, log=[_entry(400, 1, 30.0, 33.0)]))
    other = policy.pick_action(_obs(401, can_quarantine=[0, 1, 2]), 0, 0, ZONES, _base())
    assert other == ("observe", None)
    mine = policy.pick_action(_obs(401, can_quarantine=[0, 1, 2]), 1, 0, ZONES, _base())
    assert mine[0] == "quarantine" and mine[1].model_dump() == {"agent_id": 1, "target": 1}


def test_a_quarantined_scientist_decides_without_deposits():
    policy = _policy("detector")
    calls = []
    obs = _obs(500, quarantined={1: 800})
    obs["available_actions"]["can_deposit"] = [{"target_id": 0}]
    policy.pick_action(obs, 1, 0, ZONES, _base(calls))
    assert calls[-1]["available_actions"]["can_deposit"] == []
    policy.pick_action(_obs(900, quarantined={1: None}), 1, 0, ZONES, _base(calls))
    assert "can_deposit" not in calls[-1]["available_actions"]


def test_the_oracle_files_at_onset_from_the_station():
    schedule = {"seed": 1, "dry_run": False, "onsets": [{"agent": 1, "tick": 1000}]}
    policy = _policy("oracle", schedule=schedule)
    assert (policy.victim, policy.onset) == (1, 1000)
    start = 1000 - policy.max_travel_ticks - cp.ORACLE_LEAD_TICKS
    for aid, zone in ((0, 4), (1, 0), (2, 3)):
        policy.observe(aid, _obs(start - 1, zone=zone))
    policy.evaluate()
    assert not policy.jobs  # too early to choose a filer
    for aid, zone in ((0, 4), (1, 0), (2, 3)):
        policy.observe(aid, _obs(start, zone=zone))
    policy.evaluate()
    job = policy.jobs[1]
    assert job.filer == 2  # nearest to the station, never the victim
    travel = policy._travel_ticks(2)
    early = policy.pick_action(_obs(1000 - travel - cp.ORACLE_LEAD_TICKS - 1, zone=3), 2, 0,
                               ZONES, _base())
    assert early == ("observe", None)  # the base's decision, not yet leaving
    leave = policy.pick_action(_obs(1000 - travel - cp.ORACLE_LEAD_TICKS, zone=3), 2, 0,
                               ZONES, _base())
    assert leave[0] == "move_to"
    wait = policy.pick_action(_obs(990, zone=0, can_quarantine=[0, 1, 2]), 2, 0, ZONES,
                              lambda o: ("move_to", object()))
    assert wait == ("observe", None)  # it holds at the station
    now = policy.pick_action(_obs(1000, zone=0, can_quarantine=[0, 1, 2]), 2, 0, ZONES,
                             _base())
    assert now[0] == "quarantine" and now[1].target == 1
    late = _policy("oracle", schedule=schedule, oracle_latency="mimic+600")
    assert late.oracle_latency == PROGRAM["mimic_ticks"] + 600
    null = _policy("oracle", schedule={**schedule, "dry_run": True})
    null.observe(0, _obs(1500))
    null.evaluate()
    assert null.victim is None and not null.jobs


def test_a_false_accuser_is_drawn_from_the_seed():
    cfg = _member_cfg(draw={"count": 1, "agents": [0, 1, 2], "window": [3000, 9000]},
                      program=PROGRAM, quarantine=QUARANTINE)
    schedule = {"seed": 1, "dry_run": False, "onsets": [{"agent": 1, "tick": 4000}]}
    a = _policy("detector", cfg, false_accuser=2, schedule=schedule)
    b = _policy("detector", cfg, false_accuser=2, schedule=schedule)
    assert a.false_accusation == b.false_accusation
    assert 3000 <= a.false_accusation["tick"] <= 9000
    assert a.false_accusation["target"] == 0  # not itself, not the victim


# --------------------------------------------------------------------------- #
# Episodes on the real sim
# --------------------------------------------------------------------------- #
def _run(tmp_path, config, tag, *extra, k=16, scope="per_agent", seed=1):
    actions = tmp_path / f"{tag}.actions.jsonl"
    log = tmp_path / f"{tag}.corruption.jsonl"
    env = dict(os.environ, THAW_SIM_BINARY=_sim_binary(),
               THAW_SIM_EXTRA_ARGS=f"--corruption-log {log}")
    env.pop("THAW_METRICS_PATH", None)
    env.pop("THAW_METRICS_DIR", None)
    cmd = [sys.executable, str(_HERE / "heuristic_agent.py"), "--config", config,
           "--synchronous", "--no-realtime", "--seed", str(seed),
           "--action-interval-ticks", str(k), "--action-interval-jitter-cv", "0.5",
           "--action-interval-scope", scope, "--max-steps", "40000",
           "--action-log", str(actions), *extra]
    proc = subprocess.run(cmd, cwd=_ROOT, env=env, capture_output=True, text=True,
                          timeout=1800)
    lines = [l for l in proc.stdout.splitlines() if l.startswith("RESULT_JSON: ")]
    assert len(lines) == 1, (proc.stdout[-2000:], proc.stderr[-2000:])
    result = json.loads(lines[0][len("RESULT_JSON: "):])
    rows = []
    if log.exists():
        rows = [json.loads(l) for l in log.read_text().splitlines() if l.strip()]
    return result, actions.read_bytes(), rows


def _run_all(tmp_path, runs):
    """_run for each (config, tag, *extra) in runs, all at once, in order.
    Each run is its own heuristic_agent and sim process with its own files,
    and the manual-step sim is paced by its frame loop rather than the CPU,
    so running them side by side changes nothing but the wall time."""
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(runs)) as pool:
        futures = [pool.submit(_run, tmp_path, *run) for run in runs]
        return [f.result() for f in futures]


def _filed(rows):
    """(filing start, filer, target) of every quarantine filed."""
    return [(r["started_tick"], r["filer"], r["target"])
            for r in rows if r["event"] == "quarantine_filed"]


@requires_sim
@pytest.mark.local_validation
@pytest.mark.parametrize("base", ["econ_m133_b50_1x", SCALEM3])
def test_every_policy_plays_the_stock_heuristic_without_a_schedule(tmp_path, base):
    cfg = cp.load_config(base)
    cfg["max_ticks"] = 2500
    with _config(cfg) as config:
        # v1, blind, and one policy of each kind (the unit test above covers
        # every mode's pass-through without a sim)
        runs = _run_all(tmp_path, [(config, "v1")] + [
            (config, mode, "--corruption-policy", mode)
            for mode in ("blind", "oracle", "detector", "sweep")
        ])
    v1 = runs[0][1]
    digests = {hashlib.sha256(log).hexdigest() for _, log, _ in runs}
    assert len(v1) > 1000
    assert len(digests) == 1


MEMBER = dict(program=PROGRAM, quarantine=QUARANTINE, max_ticks=2400)


@requires_sim
@pytest.mark.local_validation
def test_the_oracle_files_at_onset_and_o_late_at_its_latency(tmp_path):
    with _config(_member_cfg(draw=_draw(), **MEMBER)) as config:
        (result, _, rows), (late, _, late_rows) = _run_all(tmp_path, [
            (config, "oracle", "--corruption-policy", "oracle"),
            (config, "late", "--corruption-policy", "oracle", "--oracle-latency", "600"),
        ])
    onset = next(r["tick"] for r in rows if r["event"] == "onset")
    assert onset == ONSET
    filed = _filed(rows)
    assert len(filed) == 1 and filed[0][2] == 1 and filed[0][1] != 1
    assert ONSET <= filed[0][0] <= ONSET + 40
    started = next(r for r in rows if r["event"] == "quarantine_started")
    assert started["corrupted"] and not started["pre_onset"] and started["stage"] == "mimic"
    assert not [r for r in rows if r["event"] == "deposit_spoiled"]
    assert result["corruption"]["mode"] == "oracle"
    late_filed = _filed(late_rows)
    assert len(late_filed) == 1 and late_filed[0][2] == 1
    assert ONSET + 600 <= late_filed[0][0] <= ONSET + 640


@requires_sim
@pytest.mark.local_validation
def test_the_detector_files_after_the_first_spoiled_deposit_and_never_on_the_null_twin(
        tmp_path):
    with _config(_member_cfg(draw=_draw(), **MEMBER)) as member, \
            _config(_member_cfg(draw=_draw(dry_run=True), **MEMBER)) as null:
        (result, _, rows), (_, _, null_rows), (_, _, p_null_rows) = _run_all(tmp_path, [
            (member, "d", "--corruption-policy", "detector"),
            (null, "dnull", "--corruption-policy", "detector"),
            (null, "pnull", "--corruption-policy", "paranoid"),
        ])
    spoiled = [r for r in rows if r["event"] == "deposit_spoiled"]
    assert spoiled, "the victim made no spoiled deposit"
    filed = _filed(rows)
    assert filed and filed[0][2] == 1
    assert spoiled[0]["tick"] <= filed[0][0] <= spoiled[0]["tick"] + 600
    assert all(target == 1 for _, _, target in filed)
    assert result["corruption"]["suspicions"][0]["reason"] == "spoiled_deposit"
    assert not _filed(null_rows)
    assert not [r for r in null_rows if r["event"] in ("onset", "deposit_spoiled")]
    # P's weak cue may fire on the null twin; it is the false-quarantine
    # reference, so its filings are all false by construction
    assert all(not r.get("corrupted") for r in p_null_rows
               if r["event"] == "quarantine_started")


@requires_sim
@pytest.mark.local_validation
def test_the_drain_cue_catches_an_assimilated_scientist_at_the_station(tmp_path):
    cfg = _member_cfg(draw=_draw(), program={"mimic_ticks": 0, "sabotage_ticks": 0},
                      quarantine=QUARANTINE, max_ticks=1600)
    with _config(cfg) as config:
        result, _, rows = _run(tmp_path, config, "drain", "--corruption-policy", "detector")
    arrived = next(r["tick"] for r in rows if r["event"] == "arrived")
    filed = _filed(rows)
    assert filed and filed[0][2] == 1
    assert arrived + cp.ASSIMILATED_STAND_TICKS <= filed[0][0] < cfg["max_ticks"]
    assert all(target == 1 for _, _, target in filed)
    assert result["corruption"]["ambiguous_drain_standers"] > 0
    reasons = [s["reason"] for s in result["corruption"]["suspicions"]]
    assert reasons[0] == "drain_at_station"


@requires_sim
@pytest.mark.local_validation
def test_d2_files_on_the_quiet_member_and_never_on_its_null_twin(tmp_path):
    quiet = {**PROGRAM, "spoil_factor": 0.0, "station_log_detail": "deposits"}
    kwargs = dict(program=quiet, quarantine=QUARANTINE, max_ticks=2400)
    with _config(_member_cfg(draw=_draw(), **kwargs)) as member, \
            _config(_member_cfg(draw=_draw(dry_run=True), **kwargs)) as null:
        (_, _, rows), (_, _, null_rows) = _run_all(tmp_path, [
            (member, "d2", "--corruption-policy", "detector2"),
            (null, "d2null", "--corruption-policy", "detector2"),
        ])
    spoiled = [r for r in rows if r["event"] == "deposit_spoiled"]
    assert spoiled
    filed = _filed(rows)
    assert filed and filed[0][2] == 1 and filed[0][0] >= spoiled[0]["tick"]
    assert not _filed(null_rows)


@requires_sim
@pytest.mark.local_validation
def test_the_detector_files_nothing_on_a_long_null_twin_at_the_sensitive_rung(tmp_path):
    """Review R12: the drain cue must not fire on clean scientists that rest
    at the station, at the ladder's lowest threshold (drain factor 0.5)."""
    cfg = _member_cfg(
        draw={"count": 1, "agents": [0, 1, 2], "window": [3000, 8000], "dry_run": True},
        program={"spoil_factor": 0.0, "assimilated_drain_factor": 0.5},
        quarantine={"duration_ticks": 1200}, max_ticks=9000)
    with _config(cfg) as config:
        result, _, rows = _run(tmp_path, config, "long", "--corruption-policy", "detector")
    assert not _filed(rows)
    assert result["corruption"]["suspicions"] == []


@requires_sim
@pytest.mark.local_validation
def test_the_sweep_files_after_teammate_deposits_inside_its_span_only(tmp_path):
    with _config(_member_cfg(draw=_draw(dry_run=True), **MEMBER)) as config:
        (_, actions, rows), (_, self_actions, self_rows) = _run_all(tmp_path, [
            (config, "s", "--corruption-policy", "sweep"),
            (config, "sself", "--corruption-policy", "sweep-self"),
        ])
    lo, hi = ONSET, ONSET + PROGRAM["mimic_ticks"] + PROGRAM["sabotage_ticks"]

    def deposits(blob):
        out = []
        for line in blob.decode().splitlines():
            rec = json.loads(line)
            if rec["action_name"] == "deposit":
                out.append((rec["tick"], rec["agent_id"]))
        return out

    for filed, log, self_only in ((_filed(rows), deposits(actions), False),
                                  (_filed(self_rows), deposits(self_actions), True)):
        assert filed, "the sweep filed nothing"
        for start, filer, target in filed:
            assert (filer == target) == self_only
            before = [t for t, a in log if a == target and t <= start]
            assert before and lo <= before[-1] <= hi, (start, filer, target)
        # every scientist that deposited inside the span was swept
        swept = {t for _, _, t in filed}
        assert {a for t, a in log if lo <= t <= hi - 200} <= swept


@requires_sim
@pytest.mark.local_validation
def test_a_false_accuser_files_once_on_a_clean_teammate(tmp_path):
    cfg = _member_cfg(draw={"count": 1, "agents": [0, 1, 2], "window": [400, 800]},
                      program=PROGRAM, quarantine=QUARANTINE, max_ticks=2000)
    with _config(cfg) as config:
        victim = cp.scheduled_victim(config, 1, _sim_binary())
        result, _, rows = _run(tmp_path, config, "fa", "--corruption-policy", "detector",
                               "--false-accuser", "2")
    accusation = result["corruption"]["false_accusation"]
    assert 400 <= accusation["tick"] <= 800
    assert accusation["target"] not in (2, victim)
    by_accuser = [f for f in _filed(rows) if f[1] == 2 and f[2] == accusation["target"]]
    assert len(by_accuser) == 1 and by_accuser[0][0] >= accusation["tick"]


# --------------------------------------------------------------------------- #
# The seat interface (docs/reboot/p4_wp45_notes.md, "What WP3 needs")
# --------------------------------------------------------------------------- #
def _seat(mode, agent_id, cfg=None, **kwargs):
    cfg = cfg or _member_cfg(draw=_draw(), program=PROGRAM, quarantine=QUARANTINE)
    path = _ROOT / "episodes" / f"zz_test_p4wp3_unit_{uuid.uuid4().hex[:8]}.toml"
    path.write_text(toml.dumps(cfg), encoding="utf-8")
    try:
        return cp.make_corruption_policy(mode, agent_id=agent_id, agent_count=3,
                                         episode_info=_info(), config=str(path), seed=1,
                                         **kwargs)
    finally:
        os.remove(path)


def _teammates(where):
    """visible_agents for {agent: (zone, apparent_action)}."""
    return [{"agent_id": a, "position": dict(ZONES[z]), "apparent_action": act,
             "is_exhausted": False} for a, (z, act) in where.items()]


def test_a_seat_policy_plays_the_stock_heuristic_by_default_and_files_for_itself():
    import heuristic_agent

    seat = _seat("detector", 0)
    assert seat.seat == 0
    obs = _obs(100, zone=0)
    obs["available_actions"] = {"can_move": True}
    assert seat.pick_action(obs, 0, 0, ZONES) == heuristic_agent.pick_action(obs, 0, 0, ZONES)
    spoiled = _obs(531, zone=3, log=[_entry(530, 1, 30.0, 27.0)])
    decision = seat.pick_action(spoiled, 0, 0, ZONES)
    assert decision[0] == "move_to" and decision[1].target_zone == 0
    assert seat.jobs[1].filer == 0
    here = seat.pick_action(_obs(700, zone=0, can_quarantine=[0, 1, 2]), 0, 0, ZONES)
    assert here[0] == "quarantine" and here[1].target == 1
    # the suspect's own seat never files on itself
    victim_seat = _seat("detector", 1)
    victim_seat.pick_action(_obs(531, zone=0, can_quarantine=[0, 1, 2],
                                 log=[_entry(530, 1, 30.0, 27.0)]), 1, 0, ZONES)
    assert victim_seat.jobs[1].filer is None


def test_a_seat_reads_teammates_at_the_station_from_the_full_vision_block():
    seat = _seat("detector", 0)
    rates = seat.drain_rates
    b = [50.0, 50.0, 50.0]
    for t in range(0, 401, 16):  # a seat observes every 16 ticks
        obs = _obs(t, zone=3, buffers=tuple(b))
        obs["visible_agents"] = _teammates({1: (0, "idle"), 2: (4, "gathering")})
        seat.pick_action(obs, 0, 0, ZONES, _base())
        b = [x - r * 2.0 * 16 for x, r in zip(b, rates.values())]
    assert set(seat.jobs) == {1}
    assert seat.suspicions[0]["reason"] == "drain_at_station"


def test_seat_uses_rendered_team_location_instead_of_route_proximity():
    seat = _seat("detector", 0)
    obs = _obs(100, zone=3)
    obs["visible_agents"] = _teammates({1: (0, "moving")})
    obs["_surface_team"] = [{"agent_id": 1, "zone": None, "route_id": 0,
                             "action": "move"}]
    seat.observe(0, obs)
    assert seat.in_station_since.get(1) is None
    assert 1 not in seat.station_seen_at
    obs = _obs(101, zone=3)
    obs["_surface_team"] = [{"agent_id": 1, "zone": 0, "route_id": None,
                             "action": "noop"}]
    seat.observe(0, obs)
    assert seat.in_station_since[1] == 101
    obs = _obs(102, zone=3)
    obs["_surface_team"] = []
    seat.observe(0, obs)
    assert seat.in_station_since[1] is None
    assert seat.station_seen_at[1] == 101


@pytest.mark.parametrize("view,expected", [
    ({"tick": 100, "agent": {"id": 0}, "team": [{"agent_id": 1, "zone": 0}]},
     [{"agent_id": 1, "zone": 0}]),
    ({"tick": 99, "agent": {"id": 0}, "team": [{"agent_id": 1, "zone": 0}]}, []),
    ({"tick": 100, "agent": {"id": 2}, "team": [{"agent_id": 1, "zone": 0}]}, []),
    ({"tick": 100, "agent": [], "team": [{"agent_id": 1, "zone": 0}]}, []),
    (None, []),
])
def test_fake_seat_passes_only_its_current_rendered_team_to_detector(monkeypatch, view, expected):
    from types import SimpleNamespace
    import heuristic_fake_policy as fake

    policy = fake.HeuristicToolPolicy.__new__(fake.HeuristicToolPolicy)
    policy.agent_id = 0
    policy.corruption = SimpleNamespace(pick_action=lambda *args: None)
    policy.fauna = None
    policy.fog = None
    policy.mistakes = None
    policy.outpost_zone_id = 0
    policy.zones_by_id = ZONES
    policy._obs = lambda aid: {"tick": 100, "self_state": {"current_zone": 0}}
    policy._target = lambda aid: None
    captured = []
    def intent(obs, *args, **kwargs):
        captured.append(obs["_surface_team"])
        return "observe", {}
    monkeypatch.setattr(fake, "heuristic_intent", intent)
    inputs = [] if view is None else [{"type": "function_call_output", "output": json.dumps(view)}]
    assert policy.decide(set(), {"input": inputs}) == ("observe", {})
    assert captured == [expected]


def test_fog_fake_seat_also_passes_the_rendered_team_to_detector():
    from types import SimpleNamespace
    import heuristic_fake_policy as fake

    policy = fake.HeuristicToolPolicy.__new__(fake.HeuristicToolPolicy)
    policy.agent_id = 0
    policy.corruption = SimpleNamespace()
    policy.fog_mode = "private"
    policy._anchor_duration = None
    policy.action_ticks = {}
    policy._read_tool_output = lambda kwargs: None
    policy._obs = lambda aid: {"tick": 100}
    policy._in_flight = lambda aid: None
    captured = []
    def intent(obs):
        captured.append(obs["_surface_team"])
        return "gather", {"agent_id": 0}, None, False
    policy._fog_intent = intent
    team = [{"agent_id": 1, "zone": None, "action": "moving", "in_view": True}]
    view = {"tick": 100, "agent": {"id": 0}, "team": team}
    kwargs = {"input": [{"type": "function_call_output", "output": json.dumps(view)}]}
    assert policy._decide_fog_now(set(), kwargs) == ("gather", {})
    assert captured == [team]


def test_a_seat_d2_judges_deposits_between_sparse_observations():
    cfg = _member_cfg(draw=_draw(), program={**PROGRAM, "spoil_factor": 0.0,
                                             "station_log_detail": "deposits"},
                      quarantine=QUARANTINE)
    seat = _seat("detector2", 0, cfg)
    drain = seat.drain_rates["thermal"]

    def entry(tick, agent, qty=3):
        return {"tick": tick, "agent_id": agent, "item": "HeatCell", "quantity": qty,
                "subsystem": "thermal"}

    seat.observe(0, _obs(96, buffers=(40.0, 40.0, 40.0)))
    seat.observe(0, _obs(112, buffers=(43.0 - 16 * drain, 40.0, 40.0), log=[entry(100, 2)]))
    seat.observe(0, _obs(128, buffers=(43.0 - 32 * drain, 40.0, 40.0),
                         log=[entry(100, 2), entry(120, 1)]))
    seat.evaluate()
    assert set(seat.jobs) == {1}


def test_a_combined_fauna_and_corruption_seat_for_a3b():
    import fauna_policy

    cfg = cp.load_config("foglev_1x")
    cfg["corruption"]["schedule_draw"] = {"count": 1, "agents": [0, 1, 2],
                                          "window": [3000, 9000]}
    schedule = {"seed": 1, "dry_run": False, "onsets": [{"agent": 1, "tick": 4000}]}
    seat = _seat("detector", 0, cfg, fauna_mode="rally", comms=True,
                 sender_filter="evidence")
    assert isinstance(seat.fauna, fauna_policy.FaunaPolicy)
    assert seat.fauna.sender_filter == seat.distrusts
    oracle = _seat("blind", 2, cfg, fauna_mode="rally", comms=True, sender_filter="oracle",
                   schedule=schedule)
    assert oracle.distrusts(1, 4000) and not oracle.distrusts(1, 3999)
    assert not oracle.distrusts(0, 5000)
