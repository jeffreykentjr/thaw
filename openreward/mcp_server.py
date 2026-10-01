"""Local stdio MCP tools for one manually stepped Thaw team episode."""

from __future__ import annotations

import copy
import json
import re
import secrets
import threading
from typing import TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from openreward.catalog_actions import CONTINUE, KIND_NAMES, CatalogMapper
from openreward.python_api import TeamSnapshot, ThawMultiSeat, Transition

MCP_ADAPTER_VERSION = 1
_CONFIG_NAME = re.compile(r"[A-Za-z0-9_]+\Z")
_MAX_SNAPSHOTS = 8


class EpisodeStatus(TypedDict):
    adapter_version: int
    tick: int
    seats: list[int]
    terminated: bool
    result: dict | None


class SeatView(TypedDict):
    tick: int
    seat: int
    observation: dict


class CloseStatus(TypedDict):
    closed: bool


class SavedState(TypedDict):
    handle: str
    tick: int


class OfferedAction(TypedDict):
    choice_id: str
    index: int
    kind: str
    action: str | dict


class ActionOffers(TypedDict):
    tick: int
    seat: int
    actions: list[OfferedAction]


class ThawMcpEpisode:
    """One team episode owned by a single local MCP server process."""

    def __init__(self):
        self._binding = ThawMultiSeat()
        self._turn: Transition | None = None
        self._snapshots: dict[str, TeamSnapshot] = {}
        self._catalog: CatalogMapper | None = None
        self._offer_version = 0
        self._restored_views_to_read: set[int] = set()
        self._lock = threading.Lock()

    def reset(self, config: str, seed: int) -> EpisodeStatus:
        with self._lock:
            if not isinstance(config, str) or not _CONFIG_NAME.fullmatch(config):
                raise ValueError("config must be an episode name without a path")
            if isinstance(seed, bool) or not isinstance(seed, int) or not 0 <= seed < 2**64:
                raise ValueError("seed must be an unsigned 64-bit integer")
            self._turn = None
            self._snapshots.clear()
            self._catalog = None
            self._restored_views_to_read.clear()
            turn = self._binding.reset(config, seed)
            self._turn = turn
            self._offer_version += 1
            return self._status(turn)

    def step(self, commands: dict[str, str | dict]) -> EpisodeStatus:
        with self._lock:
            turn = self._require_turn()
            self._require_restored_views()
            if turn.terminated:
                raise RuntimeError("episode has ended; call reset")
            seats = self._binding.agent_ids
            expected = {str(seat) for seat in seats}
            if not isinstance(commands, dict) or set(commands) != expected:
                raise ValueError(f"commands must include exactly these seat IDs: {sorted(expected)}")
            for seat, action in commands.items():
                if not isinstance(action, (str, dict)):
                    raise ValueError(f"seat {seat}: action must be a wire action string or object")
                json.dumps(action, allow_nan=False)
            return self._advance({int(seat): action for seat, action in commands.items()})

    def offered_actions(self, seat: int) -> ActionOffers:
        """List currently offered concrete actions for one filtered seat."""
        with self._lock:
            turn = self._require_turn()
            if isinstance(seat, bool) or seat not in self._binding.agent_ids:
                raise ValueError(f"unknown seat ID: {seat!r}")
            if turn.terminated:
                raise RuntimeError("episode has ended; call reset or restore")
            view, commands = self._offers(turn, seat)
            return {
                "tick": turn.tick, "seat": seat,
                "actions": [
                    {"choice_id": self._choice_id(seat, index), "index": index,
                     "kind": KIND_NAMES[int(view["candidate_kinds"][index])],
                     "action": "Continue" if command is CONTINUE else copy.deepcopy(command)}
                    for index, command in enumerate(commands) if command is not None
                ],
            }

    def step_offered(self, choices: dict[str, str]) -> EpisodeStatus:
        """Select one current catalog row per seat, then advance one tick."""
        with self._lock:
            turn = self._require_turn()
            self._require_restored_views()
            if turn.terminated:
                raise RuntimeError("episode has ended; call reset or restore")
            expected = {str(seat) for seat in self._binding.agent_ids}
            if not isinstance(choices, dict) or set(choices) != expected:
                raise ValueError(f"choices must include exactly these seat IDs: {sorted(expected)}")
            commands = {}
            for seat in self._binding.agent_ids:
                choice = choices[str(seat)]
                if not isinstance(choice, str):
                    raise ValueError(f"seat {seat}: choice ID must be a string")
                _, candidates = self._offers(turn, seat)
                offered = {self._choice_id(seat, index): command
                           for index, command in enumerate(candidates)
                           if command is not None}
                if choice not in offered:
                    raise ValueError(f"seat {seat}: choice is stale or not offered")
                command = offered[choice]
                if command is not CONTINUE:
                    commands[seat] = command
            return self._advance(commands)

    def _choice_id(self, seat: int, index: int) -> str:
        return f"{self._offer_version}:{seat}:{index}"

    def _offers(self, turn: Transition, seat: int):
        if self._catalog is None:
            self._catalog = CatalogMapper(
                self._binding.episode_layout, self._binding.outpost_location,
                self._binding.episode_info, message_actions=True,
            )
        return self._catalog.project(
            turn.observations[seat], turn.tick, turn.terminated, seat_id=seat,
        )

    def _advance(self, commands: dict[int, str | dict]) -> EpisodeStatus:
        self._turn = None
        turn = self._binding.step(commands)
        self._turn = turn
        self._offer_version += 1
        return self._status(turn)

    def _require_restored_views(self) -> None:
        if self._restored_views_to_read:
            raise RuntimeError("read each restored seat view before taking an action")

    def observe(self, seat: int) -> SeatView:
        with self._lock:
            turn = self._require_turn()
            if isinstance(seat, bool) or seat not in self._binding.agent_ids:
                raise ValueError(f"unknown seat ID: {seat!r}")
            self._restored_views_to_read.discard(seat)
            return {"tick": turn.tick, "seat": seat,
                    "observation": copy.deepcopy(turn.observations[seat])}

    def save(self) -> SavedState:
        with self._lock:
            self._require_turn()
            if len(self._snapshots) >= _MAX_SNAPSHOTS:
                raise RuntimeError(f"at most {_MAX_SNAPSHOTS} saved states per episode")
            snapshot = self._binding.save_snapshot()
            handle = secrets.token_urlsafe(18)
            while handle in self._snapshots:
                handle = secrets.token_urlsafe(18)
            self._snapshots[handle] = snapshot
            return {"handle": handle, "tick": snapshot.tick}

    def restore(self, handle: str) -> EpisodeStatus:
        with self._lock:
            self._require_turn()
            if not isinstance(handle, str) or handle not in self._snapshots:
                raise ValueError("unknown saved-state handle")
            turn = self._binding.restore_snapshot(self._snapshots[handle])
            self._turn = turn
            self._offer_version += 1
            self._restored_views_to_read = set(self._binding.agent_ids)
            return self._status(turn)

    def close(self) -> CloseStatus:
        with self._lock:
            self._turn = None
            self._snapshots.clear()
            self._catalog = None
            self._restored_views_to_read.clear()
            self._binding.close()
            self._offer_version += 1
            return {"closed": True}

    def _require_turn(self) -> Transition:
        if self._turn is None:
            raise RuntimeError("reset must be called before using the episode")
        return self._turn

    def _status(self, turn: Transition) -> EpisodeStatus:
        return {"adapter_version": MCP_ADAPTER_VERSION, "tick": turn.tick,
                "seats": list(self._binding.agent_ids), "terminated": turn.terminated,
                "result": copy.deepcopy(turn.result)}


def create_server() -> tuple[MCPServer, ThawMcpEpisode]:
    episode = ThawMcpEpisode()
    server = MCPServer("thaw-local-team")

    @server.tool(structured_output=True)
    def reset_episode(config: str, seed: int) -> EpisodeStatus:
        """Start a named local episode in manual mode and return its first tick."""
        try:
            return episode.reset(config, seed)
        except (ValueError, FileNotFoundError) as exc:
            raise ToolError(str(exc)) from exc

    @server.tool(structured_output=True)
    def step_episode(commands: dict[str, str | dict]) -> EpisodeStatus:
        """Send one wire action per seat, then advance exactly one tick.

        Use string seat IDs and actions such as "Noop" or
        {"Move": {"target": {"x": 1, "y": 0}}}. Every seat is required.
        Read each restored filtered view with observe_seat before stepping.
        """
        try:
            return episode.step(commands)
        except (ValueError, TypeError, RuntimeError) as exc:
            raise ToolError(str(exc)) from exc

    @server.tool(structured_output=True)
    def list_offered_actions(seat: int) -> ActionOffers:
        """List this scientist's concrete actions from its filtered view.

        Each row has a choice_id for step_offered_actions. Continue keeps the
        scientist's current action; Noop cancels it. Offers expire on the
        next step, reset, or restore.
        """
        try:
            return episode.offered_actions(seat)
        except (ValueError, TypeError, RuntimeError) as exc:
            raise ToolError(str(exc)) from exc

    @server.tool(structured_output=True)
    def step_offered_actions(choices: dict[str, str]) -> EpisodeStatus:
        """Choose one current choice_id per string seat ID and advance one tick.

        List offers for each seat first. A choice ID belongs to one seat and
        one paused state. After restore, read every seat view before stepping.
        Invalid or stale choices leave the episode untouched.
        """
        try:
            return episode.step_offered(choices)
        except (ValueError, TypeError, RuntimeError) as exc:
            raise ToolError(str(exc)) from exc

    @server.tool(structured_output=True)
    def observe_seat(seat: int) -> SeatView:
        """Read only one scientist's filtered observation at the current tick."""
        try:
            return episode.observe(seat)
        except (ValueError, RuntimeError) as exc:
            raise ToolError(str(exc)) from exc

    @server.tool(structured_output=True)
    def save_episode() -> SavedState:
        """Save the current paused team state under an episode-local opaque handle."""
        try:
            return episode.save()
        except RuntimeError as exc:
            raise ToolError(str(exc)) from exc

    @server.tool(structured_output=True)
    def restore_episode(handle: str) -> EpisodeStatus:
        """Restore a saved team state and return its current tick and result status."""
        try:
            return episode.restore(handle)
        except (ValueError, RuntimeError) as exc:
            raise ToolError(str(exc)) from exc

    @server.tool(structured_output=True)
    def close_episode() -> CloseStatus:
        """Stop the current simulator. A later reset starts a new episode."""
        return episode.close()

    return server, episode


def main() -> None:
    server, episode = create_server()
    try:
        server.run(transport="stdio")
    finally:
        episode.close()


if __name__ == "__main__":
    main()
