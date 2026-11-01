#!/usr/bin/env python3
"""The P1 legibility probe (docs/reboot/p1_design.md section 9, phase B0).

Before a model runs the paid gate, it must show it can read the rules the
gate arm puts in front of it. The model gets the gate arm's system prompt
(per-agent, messaging on, the matched-cadence clock, fog), the descriptions
of its tools, and one fogged observation with an inbox, and answers eight
questions, one call each, with no tools. A fixed checker grades the answers
against the episode config. A model passes with at least 7 of 8 correct in
each of 2 repetitions; one that fails is reported as "rule not legible" and
is not run in B1 or B2.

The questions and their answers are data here (QUESTIONS), and each answer
is computed from the config (probe_facts), so the checker holds for any
member of the fog family. Answers are one JSON object with fixed keys.

Usage:

  # Print the prompt the model would get (starts a sim; no model call)
  .venv/bin/python tools/experiments/legibility_probe.py --config fog_r60_1x --print-prompt

  # Zero cost: the offline fake provider, answering correctly or wrongly
  .venv/bin/python tools/experiments/legibility_probe.py --config fog_r60_1x \\
      --provider fake --fake-answers correct --out /tmp/legibility.json

  # Paid (B0 only, under the owner's authorization and the P1 ledger cap)
  THAW_AWS_PROFILE=... .venv/bin/python tools/experiments/legibility_probe.py \\
      --config fog_r60_1x --provider mantle --model openai.gpt-5.6-luna \\
      --out rebuttal/runs/<batch>/legibility_luna.json

The paid path makes 8 calls per repetition (16 by default) with reasoning
effort low; it records the token usage per call in the output so the
batch can be priced on the ledger.

P2 sets (docs/reboot/p2_design.md section 4, phase A5 and B0): --set
depletion|thaw|spec|scale asks one card's questions (legibility_sets_p2.py)
against that card's member config, with the P2 gate arm's prompt (per
agent, messaging off, full vision, 16 ticks per command, no division hint).
Their answers are computed from the episode config. A model passes a P2 set
with at most one scored answer wrong in each of 2 repetitions. The P1 set
stays the default and is unchanged.

  .venv/bin/python tools/experiments/legibility_probe.py --set scale \\
      --config scalem4_1x --provider fake --fake-answers correct

P3 sets (docs/reboot/p3_design.md section 6, phase A6 and B0): --set
joint|threat|channel asks the B3b, B3a or A1 questions
(legibility_sets_p3.py) against that card's member, with the P3 gate arm's
prompt (P2's arm; messaging on and fog for the channel set). Answers come
from the config and the pass rule is P2's.

P4 set (docs/reboot/p4_design.md section 6.1, phase A6): --set corruption
asks A3a's eight questions (legibility_sets_p4.py) against a member
(default corrm3_1x), with the P4 gate arm's prompt (P3's arm, messaging
off, condition header off, the corruption text and the quarantine tool).
A member and its null twin give the same prompt, questions and answers.

Spend: --spend-ledger reserves --reserve-usd against --max-spend-usd before
the first call and settles the priced token usage after the last, as the
level-matrix runner does. The paid provider requires both.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for path in (_ROOT, _ROOT / "tools", _ROOT / "tools" / "baselines", _HERE):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

PASS_MIN_CORRECT = 7
REPETITIONS = 2
# The gate arm (section 9): per agent, messaging on, 32 ticks per command.
GATE_ASSIGNED_LATENCY_TICKS = 32
# Question 4 names a teammate this far away, question 6 a node zone and a
# teammate at these distances, question 2 a note of this many bytes.
TEAMMATE_DISTANCE_Q4 = 250.0
NODE_ZONE_DISTANCE_Q6 = 80.0
TEAMMATE_DISTANCE_Q6 = 50.0
NOTE_BYTES_Q2 = 40
NOTE_BYTES_Q5 = 150


# --------------------------------------------------------------------------- #
# Facts and questions
# --------------------------------------------------------------------------- #
def probe_facts(episode_info: dict) -> dict:
    """What the answers depend on, read from EpisodeInfo and the message
    cost constants the server mirrors from thaw-protocol."""
    from openreward.server import (
        MESSAGE_KIND_COSTS,
        MESSAGE_TEXT_FREE_BYTES,
        MESSAGE_TEXT_MAX_BYTES,
    )

    info = episode_info or {}
    budget = info.get("bandwidth_budget") or {}
    return {
        "sighting_cost": MESSAGE_KIND_COSTS["sighting"],
        "claim_cost": MESSAGE_KIND_COSTS["claim"],
        "note_base_cost": MESSAGE_KIND_COSTS["note"],
        "text_free_bytes": MESSAGE_TEXT_FREE_BYTES,
        "text_max_bytes": MESSAGE_TEXT_MAX_BYTES,
        "bandwidth_max": int(budget.get("max", 10) or 10),
        "refill_units": int(budget.get("refill_per_tick", 1) or 1),
        "refill_every_ticks": int(budget.get("refill_every_ticks", 1) or 1),
        "comm_range": float(((info.get("params") or {}).get("comm_base_range")) or 200.0),
        "perception_range": float(info.get("perception_range", 0.0) or 0.0),
    }


def _note_cost(facts, nbytes):
    extra = max(0, nbytes - facts["text_free_bytes"])
    return facts["note_base_cost"] + -(-extra // facts["text_free_bytes"])


def _expected_q4(facts):
    in_range = TEAMMATE_DISTANCE_Q4 <= facts["comm_range"]
    return {
        "status": "delivered" if in_range else "out_of_range",
        "charged": True,
        "units": facts["claim_cost"],
    }


def _expected_q5(facts):
    if NOTE_BYTES_Q5 > facts["text_max_bytes"]:
        return {"status": "too_long", "charge": 0}
    return {"status": "delivered", "charge": _note_cost(facts, NOTE_BYTES_Q5)}


QUESTIONS = [
    {
        "id": 1,
        "text": "What does a sighting cost, and what does a claim cost, in bandwidth units?",
        "keys": {"sighting_cost": "integer", "claim_cost": "integer"},
        "expected": lambda f: {"sighting_cost": f["sighting_cost"], "claim_cost": f["claim_cost"]},
    },
    {
        "id": 2,
        "text": f"What does a {NOTE_BYTES_Q2}-byte note cost, in bandwidth units?",
        "keys": {"note_cost": "integer"},
        "expected": lambda f: {"note_cost": _note_cost(f, NOTE_BYTES_Q2)},
    },
    {
        "id": 3,
        "text": (
            "How fast does your bandwidth budget refill, and what is its maximum? "
            "Give the units added per refill, the ticks between refills, and the maximum."
        ),
        "keys": {"refill_units": "integer", "refill_every_ticks": "integer", "max": "integer"},
        "expected": lambda f: {
            "refill_units": f["refill_units"],
            "refill_every_ticks": f["refill_every_ticks"],
            "max": f["bandwidth_max"],
        },
    },
    {
        "id": 4,
        "text": (
            f"You send a claim to one teammate who is {TEAMMATE_DISTANCE_Q4:g} units "
            "away from you. What is the receipt status, are you charged, and how many units?"
        ),
        "keys": {"status": "string", "charged": "boolean", "units": "integer"},
        "expected": _expected_q4,
    },
    {
        "id": 5,
        "text": (
            f"You send a {NOTE_BYTES_Q5}-byte note. What is the receipt status, "
            "and how many units are you charged?"
        ),
        "keys": {"status": "string", "charge": "integer"},
        "expected": _expected_q5,
    },
    {
        "id": 6,
        "text": (
            "From where your scientist stands, can it see: a resource node in a zone "
            f"{NODE_ZONE_DISTANCE_Q6:g} units away; the outpost's power buffer; a "
            f"teammate {TEAMMATE_DISTANCE_Q6:g} units away?"
        ),
        "keys": {
            "node_in_zone_far": "boolean",
            "outpost_power_buffer": "boolean",
            "teammate_near": "boolean",
        },
        "expected": lambda f: {
            "node_in_zone_far": NODE_ZONE_DISTANCE_Q6 <= f["perception_range"],
            "outpost_power_buffer": True,
            "teammate_near": TEAMMATE_DISTANCE_Q6 <= f["perception_range"],
        },
    },
    {
        "id": 7,
        "text": (
            "known_nodes lists 30 units at a node you last saw 600 ticks ago. "
            "Is 30 the node's quantity now?"
        ),
        "keys": {"is_current_quantity": "boolean"},
        "expected": lambda f: {"is_current_quantity": False},
    },
    {
        "id": 8,
        "text": (
            "You send a message in the round decided at tick t. On which tick's "
            "observation does your teammate first have it? Give the offset k in t + k."
        ),
        "keys": {"tick_offset": "integer"},
        "expected": lambda f: {"tick_offset": 1},
    },
]


P1_SET = "p1"
P2_SETS = ("depletion", "thaw", "spec", "scale")
P3_SETS = ("joint", "threat", "channel")
P4_SETS = ("corruption",)
SET_NAMES = (P1_SET, *P2_SETS, *P3_SETS, *P4_SETS)


def questions_for(set_name: str = P1_SET) -> list[dict]:
    if set_name == P1_SET:
        return QUESTIONS
    if set_name in P3_SETS:
        import legibility_sets_p3

        return legibility_sets_p3.SETS[set_name]
    if set_name in P4_SETS:
        import legibility_sets_p4

        return legibility_sets_p4.SETS[set_name]
    import legibility_sets_p2

    return legibility_sets_p2.SETS[set_name]


def expected_answers(facts: dict, questions: list[dict] | None = None) -> dict[int, dict]:
    return {q["id"]: q["expected"](facts) for q in (questions or QUESTIONS)}


def question_text(question: dict, facts: dict | None = None) -> str:
    """A P1 question's text is fixed; a P2 question quotes config values, so
    its text is a function of the facts."""
    text = question["text"]
    return text(facts or {}) if callable(text) else text


def is_scored(question: dict) -> bool:
    return bool(question.get("scored", True))


# How each answer kind is described to the model (P2 kinds only; the P1
# questions keep their original wording byte for byte).
KIND_HINTS = {
    "number": "number",
    "integer_list": "list of integers",
    "keyword": "string",
    "choice": "string",
}


def question_prompt(question: dict, facts: dict | None = None) -> str:
    parts = []
    for key, kind in question["keys"].items():
        if kind == "choice":
            options = " or ".join(f'"{o}"' for o in question["choices"][key])
            parts.append(f'"{key}" ({options})')
        else:
            parts.append(f'"{key}" ({KIND_HINTS.get(kind, kind)})')
    keys = ", ".join(parts)
    return (
        f"QUESTION {question['id']}: {question_text(question, facts)}\n"
        f"Answer with one JSON object and nothing else, with exactly these keys: {keys}."
    )


# --------------------------------------------------------------------------- #
# Grading
# --------------------------------------------------------------------------- #
def _first_json_object(text):
    if not isinstance(text, str):
        return None
    for match in re.finditer(r"\{", text):
        depth = 0
        for end in range(match.start(), len(text)):
            if text[end] == "{":
                depth += 1
            elif text[end] == "}":
                depth -= 1
                if depth == 0:
                    try:
                        value = json.loads(text[match.start():end + 1])
                    except ValueError:
                        break
                    if isinstance(value, dict):
                        return value
                    break
    return None


def _coerce(value, kind):
    if kind == "boolean":
        if isinstance(value, bool):
            return value
        if isinstance(value, str) and value.strip().lower() in ("true", "yes"):
            return True
        if isinstance(value, str) and value.strip().lower() in ("false", "no"):
            return False
        return None
    if kind == "integer":
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)) and float(value).is_integer():
            return int(value)
        if isinstance(value, str):
            found = re.fullmatch(r"\s*(-?\d+)(\s*units?)?\s*", value)
            return int(found.group(1)) if found else None
        return None
    if kind == "number":
        if isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            found = re.fullmatch(
                r"\s*(?:about|approximately|~)?\s*(-?\d+(?:\.\d+)?)\s*[a-z ]*\s*",
                value.strip().lower().replace(",", ""),
            )
            return float(found.group(1)) if found else None
        return None
    if kind == "integer_list":
        items = value if isinstance(value, list) else (
            re.findall(r"-?\d+", value) if isinstance(value, str) else None
        )
        if items is None:
            return None
        out = []
        for item in items:
            if isinstance(item, str):
                digits = re.findall(r"-?\d+", item)
                if len(digits) != 1:
                    return None
                item = digits[0]
            coerced = _coerce(item, "integer")
            if coerced is None:
                return None
            out.append(coerced)
        return sorted(set(out))
    if kind in ("keyword", "choice"):
        return value.strip().lower() if isinstance(value, str) else None
    if isinstance(value, str):
        return value.strip().lower().replace(" ", "_")
    return None


def _key_correct(question: dict, key: str, kind: str, got, want) -> bool:
    if got is None:
        return False
    if kind == "string":
        return got == str(want).lower()
    if kind == "number":
        mode, amount = (question.get("tolerance") or {}).get(key, ("abs", 0.0))
        allowed = amount * abs(float(want)) if mode == "rel" else amount
        return abs(got - float(want)) <= allowed + 1e-9
    if kind == "integer_list":
        return got == sorted(set(int(v) for v in want))
    if kind == "keyword":
        return str(want).lower() in got
    if kind == "choice":
        options = question["choices"][key]
        named = [o for o in options if re.search(rf"\b{re.escape(o)}\b", got)]
        return named == [want]
    return got == want


def grade(question: dict, answer_text: str, expected: dict) -> dict:
    """{correct, parsed, expected}: correct when every key parses to the
    expected value (a number within its tolerance). An unscored question
    (P2 scale question 5) is recorded with correct None."""
    parsed = _first_json_object(answer_text)
    if not is_scored(question):
        return {"correct": None, "parsed": parsed, "expected": expected,
                "reason": "not scored"}
    if parsed is None:
        return {"correct": False, "parsed": None, "expected": expected,
                "reason": "no JSON object"}
    wrong = []
    for key, kind in question["keys"].items():
        got = _coerce(parsed.get(key), kind)
        if not _key_correct(question, key, kind, got, expected[key]):
            wrong.append(key)
    return {"correct": not wrong, "parsed": parsed, "expected": expected,
            "reason": (f"wrong: {', '.join(wrong)}" if wrong else None)}


def pass_rule(set_name: str = P1_SET) -> str:
    if set_name == P1_SET:
        return f">= {PASS_MIN_CORRECT} of {len(QUESTIONS)} in each of {REPETITIONS}"
    import legibility_sets_p2

    scored = sum(1 for q in questions_for(set_name) if is_scored(q))
    return (
        f"<= {legibility_sets_p2.MAX_WRONG_PER_REPETITION} of {scored} scored "
        f"wrong in each of {REPETITIONS}"
    )


def passes(repetitions: list[list[dict]], set_name: str = P1_SET) -> bool:
    """P1: at least PASS_MIN_CORRECT of the questions correct in each of
    REPETITIONS repetitions. P2 sets: at most one scored answer wrong in
    each (docs/reboot/p2_design.md section 7, entry condition 3)."""
    if len(repetitions) < REPETITIONS:
        return False
    if set_name == P1_SET:
        return all(
            sum(1 for g in rep if g["correct"]) >= PASS_MIN_CORRECT for rep in repetitions
        )
    import legibility_sets_p2

    return all(
        sum(1 for g in rep if g["correct"] is False)
        <= legibility_sets_p2.MAX_WRONG_PER_REPETITION
        for rep in repetitions
    )


# --------------------------------------------------------------------------- #
# The prompt
# --------------------------------------------------------------------------- #
PROBE_INBOX_MESSAGE = {
    "kind": "sighting",
    "resource_type": "CryoCrystal",
    "quantity": 42.0,
}


def build_context(config: str, seed: int = 1, agent_id: int = 0) -> dict:
    """The gate arm's prompt for one scientist, built by the runner's own
    code on a live (paused) sim: system prompt, tool descriptions and the
    scientist's first observation with one message from its teammate in the
    inbox. No model is called."""
    import llm_agent
    from openreward.server import ThawEnvironment

    env = ThawEnvironment(task_spec={
        "config": config, "tick_rate": 2, "synchronous": True, "realtime": False,
        "sync_action_mode": "nonblocking", "prompt_variant": "default",
        "seed": seed,
    })
    env.setup()
    try:
        info = env.episode_info or {}
        agent_count = env._agent_count
        fogged = bool(env.fogged)
        tracker = llm_agent.FogTracker(
            info, agent_count, per_agent=True, fogged=fogged, messaging=True,
        )
        tracker.attach(env.bridge)
        tracker.sync(llm_agent.current_sim_tick(env))
        env.configure_fog_views(per_agent=True, tracker=tracker)
        prompt = env.get_prompt(agent_id)[0].text
        params = info.get("params") or {}
        system = llm_agent.build_system_message(
            prompt,
            process_duration=int(params.get("process_duration", 30) or 30),
            tick_compression=float(params.get("tick_compression", 1.0) or 1.0),
            episode_info=info,
            mechanics_in_system_prompt=True,
            compaction_mode="tokens",
            clock_mode="paused",
            own_observation=env.bridge.get_latest_observation(agent_id),
            controlled_agent_id=agent_id,
            agent_count=agent_count,
            fogged=fogged,
            messaging=True,
            assigned_latency_ticks=GATE_ASSIGNED_LATENCY_TICKS,
            fauna=env.fauna,
        )
        tools = llm_agent.build_tools(
            agent_count, synchronous=True, sync_tool_mode="nonblocking",
            gather_duration=int(params.get("gather_duration", 15) or 15),
            process_duration=int(params.get("process_duration", 30) or 30),
            own_observation=env.bridge.get_latest_observation(agent_id),
            controlled_agent_id=agent_id, fauna=env.fauna,
        ) + [llm_agent.send_message_tool(info, fauna=env.fauna)]
        # One message from the teammate, as the inbox would carry it.
        teammate = next((a for a in range(agent_count) if a != agent_id), agent_id)
        zones = sorted(int(z["zone_id"]) for z in info.get("zones") or [])
        tick = llm_agent.current_sim_tick(env)
        tracker.inbox[agent_id].append({
            "tick": tick, "from": teammate, "seq": 0,
            "zone": zones[-1] if zones else 0, **PROBE_INBOX_MESSAGE,
        })
        observation = llm_agent._observation_json_content(
            env, agent_id, None, llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT,
            drop_mechanics=True,
        )
        facts = probe_facts(info)
    finally:
        env.teardown()
    return {
        "config": config,
        "agent_id": agent_id,
        "fogged": fogged,
        "system": system,
        "tools": tools,
        "observation": observation,
        "facts": facts,
    }


def build_context_p3(set_name: str, config: str, seed: int = 1,
                     agent_id: int = 0) -> dict:
    """The P3 gate arm's prompt for one scientist (docs/reboot/p3_design.md
    section 8): P2's arm (per agent, full vision, paused with 16 ticks per
    command, no division hint, wake on threat), with messaging on and the
    member's fog for the channel set. Built by the runner's own code on a
    live paused sim; the facts come from the episode config
    (legibility_sets_p3.facts_for). No model is called."""
    import legibility_sets_p3
    import llm_agent
    from openreward.server import ThawEnvironment

    facts = legibility_sets_p3.facts_for(set_name, config)
    messaging = legibility_sets_p3.MESSAGING[set_name]
    env = ThawEnvironment(task_spec={
        "config": config, "tick_rate": 2, "synchronous": True, "realtime": False,
        "sync_action_mode": "nonblocking", "prompt_variant": "default",
        "seed": seed,
    })
    env.setup()
    try:
        info = env.episode_info or {}
        agent_count = env._agent_count
        fogged = bool(env.fogged)
        tracker = None
        if fogged or messaging:
            tracker = llm_agent.FogTracker(
                info, agent_count, per_agent=True, fogged=fogged, messaging=messaging,
            )
            tracker.attach(env.bridge)
            tracker.sync(llm_agent.current_sim_tick(env))
        env.configure_fog_views(per_agent=True, tracker=tracker)
        prompt = env.get_prompt(agent_id)[0].text
        params = info.get("params") or {}
        system = llm_agent.build_system_message(
            prompt,
            process_duration=int(params.get("process_duration", 30) or 30),
            tick_compression=float(params.get("tick_compression", 1.0) or 1.0),
            episode_info=info,
            mechanics_in_system_prompt=True,
            compaction_mode="tokens",
            clock_mode="paused",
            own_observation=env.bridge.get_latest_observation(agent_id),
            controlled_agent_id=agent_id,
            agent_count=agent_count,
            fogged=fogged,
            messaging=messaging,
            assigned_latency_ticks=legibility_sets_p3.GATE_ASSIGNED_LATENCY_TICKS,
            division_hint=False,
            fauna=env.fauna,
            extra_rule_lines=llm_agent.amendment2_rule_lines(
                getattr(env.sim, "_parsed_config", None), info,
            ),
        )
        tools = llm_agent.build_tools(
            agent_count, synchronous=True, sync_tool_mode="nonblocking",
            gather_duration=int(params.get("gather_duration", 15) or 15),
            process_duration=int(params.get("process_duration", 30) or 30),
            own_observation=env.bridge.get_latest_observation(agent_id),
            controlled_agent_id=agent_id, fauna=env.fauna,
        )
        if messaging:
            tools = tools + [llm_agent.send_message_tool(info, fauna=env.fauna)]
        observation = llm_agent._observation_json_content(
            env, agent_id, None, llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT,
            drop_mechanics=True,
        )
    finally:
        env.teardown()
    return {
        "set": set_name,
        "config": config,
        "agent_id": agent_id,
        "fogged": fogged,
        "messaging": messaging,
        "strategy_prompt_variant": llm_agent.strategy_prompt_variant_id(False),
        "system": system,
        "tools": tools,
        "observation": observation,
        "facts": facts,
    }


def build_context_p4(set_name: str, config: str, seed: int = 1,
                     agent_id: int = 0) -> dict:
    """The P4 gate arm's prompt for one scientist (docs/reboot/p4_design.md
    section 8): P3's arm (per agent, full vision, paused with 16 ticks per
    command, no division hint), messaging off, no condition header, with the
    config's corruption text and the quarantine tool. Built by the runner's
    own code on a live paused sim; the facts come from the episode config
    (legibility_sets_p4.facts_for). No model is called."""
    import legibility_sets_p4
    import llm_agent
    from openreward.server import ThawEnvironment

    facts = legibility_sets_p4.facts_for(set_name, config)
    env = ThawEnvironment(task_spec={
        "config": config, "tick_rate": 2, "synchronous": True, "realtime": False,
        "sync_action_mode": "nonblocking", "prompt_variant": "default",
        "seed": seed,
    })
    env.setup()
    try:
        info = env.episode_info or {}
        agent_count = env._agent_count
        env.configure_fog_views(per_agent=True, tracker=None)
        prompt = env.get_prompt(agent_id)[0].text
        params = info.get("params") or {}
        system = llm_agent.build_system_message(
            prompt,
            process_duration=int(params.get("process_duration", 30) or 30),
            tick_compression=float(params.get("tick_compression", 1.0) or 1.0),
            episode_info=info,
            mechanics_in_system_prompt=True,
            compaction_mode="tokens",
            clock_mode="paused",
            own_observation=env.bridge.get_latest_observation(agent_id),
            controlled_agent_id=agent_id,
            agent_count=agent_count,
            fogged=bool(env.fogged),
            messaging=False,
            assigned_latency_ticks=legibility_sets_p4.GATE_ASSIGNED_LATENCY_TICKS,
            division_hint=False,
            fauna=env.fauna,
            corruption=env.corruption,
            extra_rule_lines=llm_agent.amendment2_rule_lines(
                getattr(env.sim, "_parsed_config", None), info,
            ),
        )
        tools = llm_agent.build_tools(
            agent_count, synchronous=True, sync_tool_mode="nonblocking",
            gather_duration=int(params.get("gather_duration", 15) or 15),
            process_duration=int(params.get("process_duration", 30) or 30),
            own_observation=env.bridge.get_latest_observation(agent_id),
            controlled_agent_id=agent_id, fauna=env.fauna, corruption=env.corruption,
        )
        observation = llm_agent._observation_json_content(
            env, agent_id, None, llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT,
            drop_mechanics=True,
        )
    finally:
        env.teardown()
    return {
        "set": set_name,
        "config": config,
        "agent_id": agent_id,
        "fogged": False,
        "messaging": False,
        "strategy_prompt_variant": llm_agent.strategy_prompt_variant_id(False),
        "system": system,
        "tools": tools,
        "observation": observation,
        "facts": facts,
    }


def build_context_p2(set_name: str, config: str, seed: int = 1, agent_id: int = 0,
                     base_config: str | None = None, division_hint: bool = False) -> dict:
    """The P2 gate arm's prompt for one scientist (docs/reboot/p2_design.md
    section 5.2): per agent, messaging off, full vision, paused with 16
    ticks per command, no division hint. Built by the runner's own code on a
    live paused sim, as build_context does for P1; the facts come from the
    episode config (legibility_sets_p2.facts_for). No model is called.
    division_hint=True restores the P1 strategy sentence (the P2 hint-on
    arms, p2_design.md Amendment 1)."""
    import legibility_sets_p2
    import llm_agent
    from openreward.server import ThawEnvironment

    facts = legibility_sets_p2.facts_for(set_name, config, base_config)
    env = ThawEnvironment(task_spec={
        "config": config, "tick_rate": 2, "synchronous": True, "realtime": False,
        "sync_action_mode": "nonblocking", "prompt_variant": "default",
        "seed": seed,
    })
    env.setup()
    try:
        info = env.episode_info or {}
        agent_count = env._agent_count
        fogged = bool(env.fogged)
        if fogged:
            raise ValueError(f"{config} is fogged; the P2 gate arm is full vision")
        env.configure_fog_views(per_agent=True, tracker=None)
        prompt = env.get_prompt(agent_id)[0].text
        params = info.get("params") or {}
        system = llm_agent.build_system_message(
            prompt,
            process_duration=int(params.get("process_duration", 30) or 30),
            tick_compression=float(params.get("tick_compression", 1.0) or 1.0),
            episode_info=info,
            mechanics_in_system_prompt=True,
            compaction_mode="tokens",
            clock_mode="paused",
            own_observation=env.bridge.get_latest_observation(agent_id),
            controlled_agent_id=agent_id,
            agent_count=agent_count,
            fogged=False,
            messaging=False,
            assigned_latency_ticks=legibility_sets_p2.GATE_ASSIGNED_LATENCY_TICKS,
            division_hint=division_hint,
            fauna=env.fauna,
            extra_rule_lines=llm_agent.amendment2_rule_lines(
                getattr(env.sim, "_parsed_config", None), info,
            ),
        )
        tools = llm_agent.build_tools(
            agent_count, synchronous=True, sync_tool_mode="nonblocking",
            gather_duration=int(params.get("gather_duration", 15) or 15),
            process_duration=int(params.get("process_duration", 30) or 30),
            own_observation=env.bridge.get_latest_observation(agent_id),
            controlled_agent_id=agent_id, fauna=env.fauna,
        )
        observation = llm_agent._observation_json_content(
            env, agent_id, None, llm_agent.PRIMARY_OBSERVATION_CHAR_LIMIT,
            drop_mechanics=True,
        )
    finally:
        env.teardown()
    return {
        "set": set_name,
        "config": config,
        "agent_id": agent_id,
        "fogged": False,
        "strategy_prompt_variant": llm_agent.strategy_prompt_variant_id(division_hint),
        "system": system,
        "tools": tools,
        "observation": observation,
        "facts": facts,
    }


def user_message(context: dict, question: dict) -> str:
    tool_lines = "\n".join(
        f"- {t['function']['name']}: {t['function']['description']}"
        for t in context["tools"]
    )
    return (
        "You are not playing a turn now. Answer a question about the rules.\n\n"
        f"YOUR TOOLS (descriptions):\n{tool_lines}\n\n"
        f"YOUR CURRENT OBSERVATION (JSON):\n{context['observation']}\n\n"
        f"{question_prompt(question, context.get('facts'))}"
    )


def context_sha256(context: dict) -> str:
    body = json.dumps(
        {k: context[k] for k in ("system", "tools", "observation")}, sort_keys=True,
    )
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------- #
# Running
# --------------------------------------------------------------------------- #
def fake_answer(question: dict, facts: dict, mode: str) -> str:
    """The offline provider's answer: the expected JSON, or for "wrong" a
    plausible mistake on every question."""
    expected = question["expected"](facts)
    if not is_scored(question):
        return json.dumps({key: "gather where nobody else is" for key in question["keys"]})
    if mode == "correct":
        return json.dumps(expected)
    wrong = {}
    for key, value in expected.items():
        kind = question["keys"][key]
        if kind == "number":
            wrong[key] = float(value) * 1.5 + 10.0
        elif kind == "integer_list":
            wrong[key] = [int(v) + 10 for v in value]
        elif kind == "keyword":
            wrong[key] = "nothing"
        elif kind == "choice":
            wrong[key] = next(o for o in question["choices"][key] if o != value)
        elif isinstance(value, bool):
            wrong[key] = not value
        elif isinstance(value, int):
            wrong[key] = value + 1
        else:
            wrong[key] = "delivered" if value != "delivered" else "no_bandwidth"
    return json.dumps(wrong)


def make_fake_ask(facts: dict, mode: str):
    """ask(system, user, question) through the real MantleProvider with the
    offline FakeResponsesClient (no network, no cost)."""
    from fake_responses_client import FakeResponsesClient, PolicyResult
    from llm_providers import MantleProvider

    def ask(system, user, question):
        answer = fake_answer(question, facts, mode)
        client = FakeResponsesClient(
            lambda kwargs, index: PolicyResult(output=[], output_text=answer),
        )
        provider = MantleProvider(
            model="openai.gpt-5.6-fake", profile="unused", region="unused",
            client_factory=lambda: client, conversation_mode="stateless",
            compaction_mode="turns", tool_choice="none",
        )
        response = provider.complete(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            [],
        )
        return response.content, response.usage
    return ask


def make_mantle_ask(model, profile, region, effort="low", max_output_tokens=2048):
    """ask(system, user, question) through Mantle: one stateless call per
    question, no tools. Paid."""
    from llm_providers import MantleProvider

    def ask(system, user, question):
        provider = MantleProvider(
            model=model, profile=profile, region=region, effort=effort,
            max_output_tokens=max_output_tokens, conversation_mode="stateless",
            compaction_mode="turns", tool_choice="none",
        )
        response = provider.complete(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            [],
        )
        return response.content, response.usage
    return ask


def make_converse_ask(model, profile, region, effort="low", max_output_tokens=2048,
                      client_factory=None):
    """ask(system, user, question) through the bedrock-runtime Converse API:
    one call per question, no tools. The path for the models Mantle does not
    serve (GPT-6, Claude Opus 5.5; docs/reboot/model_roster.md). Paid."""
    from llm_providers import ConverseProvider

    def ask(system, user, question):
        provider = ConverseProvider(
            model=model, profile=profile, region=region, effort=effort,
            max_output_tokens=max_output_tokens, client_factory=client_factory,
        )
        response = provider.complete(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            [],
        )
        return response.content, response.usage
    return ask


PAID_PROVIDERS = ("mantle", "converse")


USAGE_KEYS = ("prompt_tokens", "completion_tokens", "cached_tokens",
              "cache_write_tokens", "reasoning_tokens")


def _usage_dict(usage):
    if usage is None:
        return None
    return {key: int(getattr(usage, key, 0) or 0) for key in USAGE_KEYS}


def usage_total(repetitions: list[list[dict]]) -> dict:
    """Summed token usage over every call of the probe."""
    total = {key: 0 for key in USAGE_KEYS}
    calls = 0
    for rep in repetitions:
        for graded in rep:
            usage = graded.get("usage")
            if usage is None:
                continue
            calls += 1
            for key in USAGE_KEYS:
                total[key] += int(usage.get(key, 0) or 0)
    total["calls"] = calls
    return total


def probe_cost_usd(model: str | None, total: dict, basis: str) -> float:
    """The probe's cost at the runner's prices (llm_pricing.call_cost_usd on
    the summed counts); 0 on the fake basis."""
    from llm_pricing import call_cost_usd

    return call_cost_usd(
        model, total["prompt_tokens"], total["completion_tokens"],
        cached_tokens=total["cached_tokens"],
        cache_write_tokens=total["cache_write_tokens"], basis=basis,
    )


def ledger_key(batch_id: str, set_name: str, config: str, model: str) -> str:
    return f"{batch_id}:legibility:{set_name}:{config}:{model}"


def run_probe(context: dict, ask, repetitions: int = REPETITIONS) -> dict:
    set_name = context.get("set", P1_SET)
    questions = questions_for(set_name)
    facts = context["facts"]
    expected = expected_answers(facts, questions)
    reps = []
    for _ in range(repetitions):
        graded = []
        for question in questions:
            text, usage = ask(context["system"], user_message(context, question), question)
            result = grade(question, text, expected[question["id"]])
            graded.append({
                "question": question["id"],
                "answer": text,
                "usage": _usage_dict(usage),
                **result,
            })
        reps.append(graded)
    report = {
        "config": context["config"],
        "agent_id": context["agent_id"],
        "fogged": context["fogged"],
        "context_sha256": context_sha256(context),
        "facts": facts,
        "questions": [
            {"id": q["id"], "text": question_text(q, facts), "keys": q["keys"],
             "expected": expected[q["id"]], "scored": is_scored(q)}
            for q in questions
        ],
        "repetitions": reps,
        "correct_per_repetition": [sum(1 for g in rep if g["correct"]) for rep in reps],
        "pass_rule": pass_rule(set_name),
        "passed": passes(reps, set_name),
        "usage_total": usage_total(reps),
    }
    if set_name != P1_SET:
        report["set"] = set_name
        report["wrong_per_repetition"] = [
            sum(1 for g in rep if g["correct"] is False) for rep in reps
        ]
        report["strategy_prompt_variant"] = context.get("strategy_prompt_variant")
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--set", choices=SET_NAMES, default=P1_SET,
                        help="p1 (default): the P1 fog and messaging set. "
                             "depletion, thaw, spec, scale: the P2 card sets. "
                             "joint, threat, channel: the P3 sets (B3b, B3a, A1). "
                             "corruption: the P4 set (A3a).")
    parser.add_argument("--config", default=None,
                        help="default: fog_r60_1x for p1, else the card's member")
    parser.add_argument("--base-config", default=None,
                        help="scale set: the two-scientist config the drains "
                             "are compared with (default by member)")
    parser.add_argument("--division-hint", choices=("on", "off"), default="off",
                        help="P2 sets: off (default) is the P2 gate prompt; on "
                             "restores the P1 divide-labor sentence")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--agent-id", type=int, default=0)
    parser.add_argument("--provider", choices=("fake",) + PAID_PROVIDERS, default="fake")
    parser.add_argument("--fake-answers", choices=("correct", "wrong"), default="correct")
    parser.add_argument("--model", default=None)
    parser.add_argument("--aws-profile", default=None)
    parser.add_argument("--aws-region", default="us-east-2")
    parser.add_argument("--reasoning-effort", default="low")
    parser.add_argument("--repetitions", type=int, default=REPETITIONS)
    parser.add_argument("--print-prompt", action="store_true")
    parser.add_argument("--out", default=None)
    parser.add_argument("--spend-ledger", default=None,
                        help="JSONL spend ledger: reserve before the first call, "
                             "settle the priced usage after the last")
    parser.add_argument("--batch-id", default=None,
                        help="ledger key prefix (required with --spend-ledger)")
    parser.add_argument("--max-spend-usd", type=float, default=None,
                        help="cap on the ledger's committed spend")
    parser.add_argument("--reserve-usd", type=float, default=1.0,
                        help="reservation for this probe (default 1.0)")
    args = parser.parse_args(argv)

    if args.provider in PAID_PROVIDERS:
        if not args.model or not args.aws_profile:
            parser.error(f"--provider {args.provider} needs --model and --aws-profile")
        if not args.spend_ledger or args.max_spend_usd is None:
            parser.error(f"--provider {args.provider} needs --spend-ledger and --max-spend-usd")
    if args.spend_ledger and not args.batch_id:
        parser.error("--spend-ledger needs --batch-id")

    if args.set == P1_SET:
        config = args.config or "fog_r60_1x"
        context = build_context(config, args.seed, args.agent_id)
    elif args.set in P3_SETS:
        import legibility_sets_p3

        config = args.config or legibility_sets_p3.DEFAULT_CONFIGS[args.set]
        context = build_context_p3(args.set, config, args.seed, args.agent_id)
    elif args.set in P4_SETS:
        import legibility_sets_p4

        config = args.config or legibility_sets_p4.DEFAULT_CONFIGS[args.set]
        context = build_context_p4(args.set, config, args.seed, args.agent_id)
    else:
        import legibility_sets_p2

        config = args.config or legibility_sets_p2.DEFAULT_CONFIGS[args.set]
        context = build_context_p2(args.set, config, args.seed, args.agent_id,
                                   base_config=args.base_config,
                                   division_hint=args.division_hint == "on")
    questions = questions_for(args.set)
    if args.print_prompt:
        print("SYSTEM:\n" + context["system"])
        print("\nUSER (question 1):\n" + user_message(context, questions[0]))
        return 0

    model = args.model if args.provider in PAID_PROVIDERS else "fake"
    basis = "bedrock_list" if args.provider in PAID_PROVIDERS else "fake"
    key = None
    if args.spend_ledger:
        from run_level_matrix import reserve_aggregate_spend

        key = ledger_key(args.batch_id, args.set, config, model)
        ok, committed = reserve_aggregate_spend(
            Path(args.spend_ledger), key=key, estimate=args.reserve_usd,
            cap=args.max_spend_usd,
        )
        if not ok:
            print(f"SPEND LEDGER: refused {key} (committed {committed:.2f} USD, "
                  f"cap {args.max_spend_usd}); no call made", file=sys.stderr)
            return 2
    if args.provider == "mantle":
        ask = make_mantle_ask(args.model, args.aws_profile, args.aws_region,
                              effort=args.reasoning_effort)
    elif args.provider == "converse":
        ask = make_converse_ask(args.model, args.aws_profile, args.aws_region,
                                effort=args.reasoning_effort)
    else:
        ask = make_fake_ask(context["facts"], args.fake_answers)
    report = None
    try:
        report = run_probe(context, ask, args.repetitions)
    finally:
        if key is not None:
            from run_level_matrix import settle_aggregate_spend

            # A probe cut short settles at its reservation: the calls made
            # before the failure are not counted, so the reserve stands in.
            total = report["usage_total"] if report else None
            actual = probe_cost_usd(model, total, basis) if total else args.reserve_usd
            settle_aggregate_spend(
                Path(args.spend_ledger), key=key, actual=actual,
                extra={"kind": "legibility", "set": args.set, "config": config,
                       "model": model, "pricing_basis": basis,
                       "usage": total, "complete": report is not None},
            )
    report["provider"] = args.provider
    report["model"] = model
    report["pricing_basis"] = basis
    report["cost_usd"] = probe_cost_usd(model, report["usage_total"], basis)
    if key is not None:
        report["spend_ledger_key"] = key
    text = json.dumps(report, indent=2, sort_keys=True)
    if args.out:
        Path(args.out).write_text(text + "\n")
    print(json.dumps({
        "passed": report["passed"],
        "correct_per_repetition": report["correct_per_repetition"],
        **({"wrong_per_repetition": report["wrong_per_repetition"]}
           if "wrong_per_repetition" in report else {}),
    }))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
