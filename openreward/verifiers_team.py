"""Verifiers v1 taskset for one local, exact-tick Thaw team episode."""

from __future__ import annotations

import json

from pydantic import Field

import verifiers.v1 as vf

from openreward.python_api import ThawMultiSeat, Transition

__all__ = ["ThawTaskset", "ThawEnv"]

TEAM_REWARD = {"win": 1.0, "partial": 0.5, "loss": 0.0, "timeout": 0.0}
ACTION_GUIDE = """Play one cooperative Thaw episode. Each turn gives the filtered
observation for every scientist at one simulator tick. Reply with a JSON object
containing exactly one Thaw wire action for each seat ID. Use "Noop" to wait.
Other actions include {"Move":{"target":{"x":40.0,"y":0.0}}} and
{"Gather":{"resource_node":42}}. Choose targets from the seat's own
available_actions and visible objects. Reply with JSON only."""


class ThawData(vf.TaskData):
    episode: str
    seed: int
    max_steps: int


class ThawTask(vf.Task[ThawData]):
    pass


class ThawTasksetConfig(vf.TasksetConfig):
    episode: str = "level0_12x"
    seed: int = Field(9, ge=0, lt=2**64)
    max_steps: int = Field(1500, ge=1)


class ThawTaskset(vf.Taskset[ThawTask, ThawTasksetConfig]):
    def load(self) -> list[ThawTask]:
        return [ThawTask(ThawData(
            idx=0,
            name=f"{self.config.episode}:{self.config.seed}",
            prompt=None,
            system_prompt=ACTION_GUIDE,
            episode=self.config.episode,
            seed=self.config.seed,
            max_steps=self.config.max_steps,
        ), self.config.task)]


class ThawEnvConfig(vf.EnvConfig):
    player: vf.AgentConfig = vf.AgentConfig(
        harness={"id": "null"}, runtime=vf.SubprocessConfig()
    )


def seat_views(turn: Transition, seats: tuple[int, ...]) -> str:
    if set(turn.observations) != set(seats):
        raise RuntimeError("simulator returned an incomplete team observation")
    if any(view.get("tick") != turn.tick for view in turn.observations.values()):
        raise RuntimeError("scientist observations are not aligned to the requested tick")
    return json.dumps({str(seat): turn.observations[seat] for seat in seats},
                      allow_nan=False, sort_keys=True)


def parse_commands(reply: str, seats: tuple[int, ...]) -> dict[int, str | dict]:
    try:
        commands = json.loads(reply)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("team action must be a JSON object") from exc
    expected = {str(seat) for seat in seats}
    if not isinstance(commands, dict) or set(commands) != expected:
        raise ValueError(f"team action must include exactly these seats: {sorted(expected)}")
    if any(not isinstance(action, (str, dict)) for action in commands.values()):
        raise ValueError("each seat action must use the Thaw wire action shape")
    return {int(seat): action for seat, action in commands.items()}


class ThawEnv(vf.Env[ThawEnvConfig]):
    async def run(self, task: ThawTask, agents: vf.Agents) -> None:
        with ThawMultiSeat() as sim:
            turn = sim.reset(task.data.episode, task.data.seed)
            seats = sim.agent_ids
            async with agents.player.interaction(task) as interaction:
                for _ in range(task.data.max_steps):
                    if turn.terminated:
                        break
                    prompt = (
                        f"Thaw tick {turn.tick}. Filtered seat observations by ID:\n"
                        + seat_views(turn, seats)
                    )
                    segment = await interaction.turn(prompt)
                    if not segment.last_reply:
                        raise RuntimeError("player stopped before the simulator ended")
                    turn = sim.step(parse_commands(segment.last_reply, seats))
                if not turn.terminated:
                    raise RuntimeError(
                        f"episode did not end within {task.data.max_steps} team steps"
                    )
                if not isinstance(turn.result, dict) or turn.result.get("outcome") not in TEAM_REWARD:
                    raise RuntimeError("simulator returned no supported terminal outcome")
                if turn.result.get("survival_ticks") != turn.tick:
                    raise RuntimeError("terminal score and seat tick disagree")
            trace = interaction.trace
            trace.record_reward("team_outcome", TEAM_REWARD[turn.result["outcome"]])
            trace.info["thaw"] = {"tick": turn.tick, "team_result": turn.result}
