"""Inspect task for one local, manually stepped Thaw team episode."""

from __future__ import annotations

import json

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ChatMessageAssistant, ChatMessageUser, ModelOutput
from inspect_ai.scorer import Score, Target, mean, scorer
from inspect_ai.solver import Generate, TaskState, solver

from openreward.observation import format_observation
from openreward.python_api import ThawMultiSeat, Transition


ACTION_GUIDE = """Play one cooperative Thaw episode. Each turn, use only the
scientists' filtered observations and their available_actions. Return a JSON
object with one action per seat ID. Wire actions include:
"Noop"
{"Move":{"target":{"x":40.0,"y":0.0}}}
{"Gather":{"resource_node":42}}
{"Process":{"input_slot":0,"station":0}}
{"Deposit":{"target":0,"slot":0}}
{"Build":{"structure_type":"FieldStation","position":{"x":40.0,"y":0.0}}}
{"Repair":{"target":5}}
{"Repel":{"zone":2}}
{"Quarantine":{"target":1}}
{"SetTeamMarker":{"text":"route open"}}
The simulator validates targets and other action details. Use IDs and legal
choices from each seat's own observation. Reply with JSON only, no prose."""


def _validate_seat_views(turn: Transition, seats: tuple[int, ...]) -> None:
    if set(turn.observations) != set(seats):
        raise RuntimeError("simulator returned an incomplete team observation")
    if any(view.get("tick") != turn.tick for view in turn.observations.values()):
        raise RuntimeError("scientist observations are not aligned to the requested tick")


def _seat_views(turn: Transition, seats: tuple[int, ...]) -> str:
    _validate_seat_views(turn, seats)
    return json.dumps({str(seat): turn.observations[seat] for seat in seats},
                      allow_nan=False, sort_keys=True)


def _seat_text_views(turn: Transition, seats: tuple[int, ...],
                     episode_info: dict) -> str:
    _validate_seat_views(turn, seats)
    if not isinstance(episode_info, dict):
        raise RuntimeError("simulator did not provide public episode information")
    return "\n\n".join(
        f"=== SCIENTIST {seat} ===\n"
        + format_observation(seat, turn.observations[seat],
                             {seat: turn.observations[seat]}, episode_info)
        for seat in seats
    )


def _parse_commands(response: str, seats: tuple[int, ...]) -> dict[int, str | dict]:
    try:
        commands = json.loads(response)
    except json.JSONDecodeError as exc:
        raise ValueError("team action must be a JSON object") from exc
    expected = {str(seat) for seat in seats}
    if not isinstance(commands, dict) or set(commands) != expected:
        raise ValueError(f"team action must include exactly these seats: {sorted(expected)}")
    if any(not isinstance(action, (str, dict)) for action in commands.values()):
        raise ValueError("each seat action must use the Thaw wire action shape")
    return {int(seat): action for seat, action in commands.items()}


@solver
def play_thaw_team(config: str, seed: int, max_steps: int = 1500,
                   scripted_noop: bool = False, observation_mode: str = "json"):
    """Drive one team with JSON actions and filtered JSON or text seat views."""
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps < 1:
        raise ValueError("max_steps must be a positive integer")
    if observation_mode not in ("json", "text"):
        raise ValueError("observation_mode must be 'json' or 'text'")

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        with ThawMultiSeat() as env:
            turn = env.reset(config, seed)
            seats = env.agent_ids
            if turn.terminated:
                raise RuntimeError("episode ended before the first team action")
            episode_info = env.episode_info if observation_mode == "text" else None
            for _ in range(max_steps):
                if observation_mode == "text":
                    prompt = (
                        f"Thaw tick {turn.tick}. Each labeled scientist block below "
                        f"is that seat's filtered text observation. Use its Available "
                        f"offers. Return only one JSON object keyed by seat ID with "
                        f"one Thaw wire action per seat. Use \"Noop\" if a seat "
                        f"should wait.\n"
                        + _seat_text_views(turn, seats, episode_info)
                    )
                else:
                    prompt = (
                        f"Thaw tick {turn.tick}. These are the filtered observations for "
                        f"each scientist, keyed by seat ID. Return only one JSON object "
                        f"with exactly the same keys and one Thaw wire action per seat. "
                        f"Use \"Noop\" if a seat should wait.\n"
                        + _seat_views(turn, seats)
                    )
                state.messages.append(ChatMessageUser(content=prompt))
                if scripted_noop:
                    response = json.dumps({str(seat): "Noop" for seat in seats})
                    state.messages.append(ChatMessageAssistant(content=response))
                    state.output = ModelOutput.from_content("scripted-noop", response)
                else:
                    state = await generate(state)
                    response = state.output.completion
                turn = env.step(_parse_commands(response, seats))
                if turn.terminated:
                    state.store.set("thaw_team_result", turn.result)
                    state.store.set("thaw_terminal_tick", turn.tick)
                    return state
            raise RuntimeError(f"episode did not end within {max_steps} team steps")

    return solve


@scorer(metrics=[mean()])
def thaw_team_result():
    """Score the simulator's shared terminal outcome, never a model claim."""
    async def score(state: TaskState, _target: Target) -> Score:
        result = state.store.get("thaw_team_result")
        if not isinstance(result, dict) or "outcome" not in result:
            raise RuntimeError("Inspect sample has no simulator terminal result")
        reward = {"win": 1.0, "partial": 0.5, "loss": 0.0, "timeout": 0.0}
        outcome = result["outcome"]
        if outcome not in reward:
            raise RuntimeError(f"unsupported simulator outcome: {outcome!r}")
        if result.get("survival_ticks") != state.store.get("thaw_terminal_tick"):
            raise RuntimeError("terminal result and seat tick disagree")
        return Score(value=reward[outcome], answer=outcome,
                     metadata={"team_result": result})

    return score


@task
def thaw_team(config: str = "level0_12x", seed: int = 9,
              max_steps: int = 1500, scripted_noop: bool = False,
              observation_mode: str = "json") -> Task:
    """Evaluate one local team from seat observations to terminal score."""
    return Task(
        dataset=[Sample(input=ACTION_GUIDE, target="team outcome")],
        solver=play_thaw_team(config, seed, max_steps, scripted_noop,
                              observation_mode),
        scorer=thaw_team_result(),
    )
