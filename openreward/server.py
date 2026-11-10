"""Thaw OpenReward environment server.

Wraps the thaw-sim Rust binary in an OpenReward Environment subclass,
translating HTTP tool calls into ZMQ actions and observations into
LLM-readable text.
"""

from __future__ import annotations

import asyncio
import contextvars
import inspect
import json
import sys
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field, model_validator

# These imports work when the installed openreward package is available.
# During local development without the package, tests can mock these.
try:
    from openreward.environments import Environment, tool, ToolOutput, TextBlock, Split
except ImportError:
    # Stub for local development / import checking
    from abc import ABC, abstractmethod

    class Environment(ABC):  # type: ignore[no-redef]
        def __init__(self, task_spec=None, secrets=None):
            self.task_spec = task_spec or {}

        def setup(self): pass
        def teardown(self): pass

        @abstractmethod
        def get_prompt(self): pass

        @classmethod
        @abstractmethod
        def list_tasks(cls, split): pass

        @classmethod
        @abstractmethod
        def list_splits(cls): pass

    def tool(fn=None, *, shared=True):  # type: ignore[no-redef]
        def _decorate(inner_fn):
            inner_fn._env_tool = True
            inner_fn._env_tool_shared = shared
            return inner_fn
        if fn is None:
            return _decorate
        return _decorate(fn)

    class ToolOutput(BaseModel):  # type: ignore[no-redef]
        blocks: list = []
        metadata: Optional[dict] = None
        reward: Optional[float] = None
        finished: bool = False

    class TextBlock(BaseModel):  # type: ignore[no-redef]
        text: str
        type: str = "text"

    class Split(BaseModel):  # type: ignore[no-redef]
        name: str
        type: str

from .corruption_text import (
    SUSPECT_MESSAGE_COST,
    SUSPECT_REASON_CODES,
    corruption_settings,
)
from .fauna_text import fauna_settings, repel_requirement_text
from .sim_manager import SimManager
from .zmq_bridge import ZmqBridge
from .observation import (
    format_initial_prompt,
    format_observation,
    is_fogged_episode,
)
from .reward import (
    ATTRIBUTION_TERMINAL,
    compute_episode_reward,
    compute_terminal_reward_from_score,
    emit_deposit_reward,
    emit_dispatch_reward,
    emit_interrupt_penalty,
    should_emit_interrupt,
    should_emit_interrupt_from_prior,
)
from . import tasks as task_module


# -- Poll-timeout scaling (A6) ------------------------------------------------

# Number of tick periods the observation-wait deadline should span, and the
# absolute floor so fast clocks still get a usable minimum.
_POLL_TICK_PERIODS = 3.0
_POLL_TIMEOUT_FLOOR_SECONDS = 2.0


def compute_poll_timeout(tick_rate: float) -> float:
    """Seconds to wait for a fresh observation, scaled to the true tick period.

    The deadline must span at least a few real tick periods; otherwise, for
    sub-1Hz tick rates the loop would give up before a single tick elapses and
    silently read a stale observation. tick_period == 1 / tick_rate, so
    _POLL_TICK_PERIODS tick periods == _POLL_TICK_PERIODS / tick_rate seconds.

    The previous implementation floored tick_rate at 1.0 in the divisor, which
    capped the deadline at _POLL_TICK_PERIODS seconds regardless of how slow the
    clock actually was (the #188 bug). We now divide by the true tick_rate and
    keep only the absolute floor. tick_rate must be > 0 (validated in setup()).
    """
    if tick_rate <= 0:
        raise ValueError(f"tick_rate must be > 0, got {tick_rate!r}")
    return max(_POLL_TIMEOUT_FLOOR_SECONDS, _POLL_TICK_PERIODS / tick_rate)


_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_RULEBOOK_PATH = _PROJECT_ROOT / "rulebook.txt"
_SYNC_BLOCKING_ACTION_TYPES = {
    "move", "gather", "process", "repel", "quarantine", "build", "repair", "maintenance",
}
_SYNC_ACTION_MODES = {"blocking", "nonblocking"}
_MAX_CLOCK_ADVANCE_TICKS = 1000
_CURRENT_STREAM_TASK_ID: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "thaw_current_stream_task_id",
    default=None,
)
_STREAM_PROGRESS_CHANNELS: dict[str, tuple[asyncio.AbstractEventLoop, asyncio.Queue[str]]] = {}


def _load_rulebook_text() -> str:
    """Static repo-root rulebook.txt (generated from route_phased).

    LEGACY FALLBACK ONLY: setup() generates the rulebook per-episode from the
    loaded config via tools/generate_rulebook (#187); this file is read only
    when that in-process build fails, and its numbers are then only correct
    for route_phased-shaped configs.
    """
    if not _RULEBOOK_PATH.exists():
        return ""
    return _RULEBOOK_PATH.read_text().strip()


def _custom_content_rulebook(text: str) -> str:
    """Keep a registry episode's rulebook from asserting default recipes."""
    lines = []
    for line in text.splitlines():
        if line.startswith(("- GeothermalOre -> HeatCell:", "- CryoCrystal -> FuelRod:",
                            "- XenofloraSample -> FilterCompound:")):
            continue
        if line == "Processing yield factors:":
            line = "Configured recipes may differ from built-in defaults; use current recipe offers."
        elif line == "Supply chains:":
            line = "Built-in supply chains (configured recipes may differ):"
        line = line.replace(
            "Each deposited good unit adds one point to its matching subsystem buffer, capped at buffer_max.",
            "Built-in supply goods add one point per unit to the matching buffer. Custom goods may refill a configured amount or be mission deliveries without a buffer effect; see custom_deposit_effects for goods you carry.",
        )
        lines.append(line)
    return "\n".join(lines)


def _generate_rulebook_text(config_name: str) -> str | None:
    """Build the SOP rulebook for the named episode config in-process (#187).

    Imports tools/generate_rulebook.py by file path (tools/ is not a package)
    and runs the same builder the CLI uses against the same TOML SimManager
    loads, so the injected rulebook always reflects the active episode's
    durations, drain rates, and tick_compression instead of the static
    route_phased snapshot in rulebook.txt. Returns None on any failure so the
    caller can fall back to the static file.
    """
    candidates = [
        _PROJECT_ROOT / "episodes" / f"{config_name}.toml",
        _PROJECT_ROOT / "episodes" / "demand" / f"{config_name}.toml",
    ]
    config_path = next((p for p in candidates if p.is_file()), None)
    if config_path is None:
        return None
    try:
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "thaw_generate_rulebook",
            _PROJECT_ROOT / "tools" / "generate_rulebook.py",
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        raw = module._load_toml_text(config_path.read_text())
        if corruption_settings(raw) is not None:
            # P4 (p4_design.md section 7.6): the rulebook names its config,
            # and a member's and its null twin's names differ, so on a config
            # with a corruption schedule it names neither.
            return module.build_rulebook_text(raw, "This episode's").strip()
        return module.build_rulebook(config_path).strip()
    except Exception as e:
        print(
            f"warn: per-episode rulebook generation failed for "
            f"{config_name!r}: {e!r}; falling back to static rulebook.txt",
            file=sys.stderr,
        )
        return None


def _normalize_action_name(name: str | None) -> str | None:
    if not name:
        return None
    normalized = name.strip().lower()
    return {
        "move": "move",
        "gather": "gather",
        "process": "process",
        "deposit": "deposit",
        "storeraw": "store_raw",
        "takeraw": "take_raw",
        "giveraw": "give_raw",
        "publishroute": "publish_route",
        "repel": "repel",
        "quarantine": "quarantine",
        "setteammarker": "set_team_marker",
        "claimteamtask": "claim_team_task",
        "releaseteamtask": "release_team_task",
        "noop": "noop",
    }.get(normalized, normalized)


def _requested_action_name(action) -> str | None:
    if isinstance(action, str):
        return _normalize_action_name(action)
    if isinstance(action, dict) and action:
        return _normalize_action_name(next(iter(action)))
    return None


def _gather_node_of(action) -> int | None:
    """The resource node a Gather wire action names, else None."""
    if isinstance(action, dict):
        params = action.get("Gather")
        if isinstance(params, dict) and params.get("resource_node") is not None:
            return int(params["resource_node"])
    return None


def _tag_gather_node(output, node_id) -> None:
    """Step metadata for a dispatched gather: gather_node_id, the node the
    handler resolved (docs/reboot/p2_design.md section 4.1, defect 2). The
    result text is unchanged; a terminal output is left alone."""
    if node_id is None or output is None:
        return
    metadata = getattr(output, "metadata", None)
    if not isinstance(metadata, dict):
        return
    if metadata.get("deferred_dispatch") or metadata.get("action_type") == "gather":
        metadata["gather_node_id"] = int(node_id)


def repel_step_metadata(agent_obs) -> dict:
    """Step metadata for a repel (docs/reboot/p3_design.md section 11, WP4):
    empty unless the agent's last action outcome is a repel, and the
    environment adds it only when fauna is on, so every other step row keeps
    its keys.

    repel_zone and repel_result come from the outcome (repel_detail is the
    sim's text, such as "leviathan repelled" or "repel contribution
    added", when it gives one). leviathan is the accumulator of the
    leviathan in that zone as the agent sees it: from its visible fauna
    when the wire carries the 0.8.0 fields, else from can_repel (the
    agent's own zone only)."""
    outcome = (agent_obs or {}).get("last_action_outcome") or {}
    executed = (outcome.get("action_executed") or {})
    submitted = (outcome.get("action_submitted") or {})
    kinds = (str(executed.get("action_type") or "").lower(),
             str(submitted.get("action_type") or "").lower())
    if "repel" not in kinds:
        return {}
    zone = executed.get("target") if kinds[0] == "repel" else submitted.get("target")
    metadata = {
        "repel_zone": zone,
        "repel_result": outcome.get("result"),
        "repel_outcome_tick": outcome.get("outcome_tick"),
    }
    if outcome.get("detail"):
        metadata["repel_detail"] = outcome.get("detail")
    leviathan = None
    for fauna in (agent_obs or {}).get("visible_fauna") or []:
        if fauna.get("fauna_type") == "leviathan" and (
                zone is None or fauna.get("current_zone") == zone):
            leviathan = {
                "fauna_id": fauna.get("fauna_id"),
                "zone_id": fauna.get("current_zone"),
            }
            for key in ("repel_points", "repel_window_remaining", "departs_in_ticks"):
                if fauna.get(key) is not None:
                    leviathan[key] = fauna.get(key)
            break
    can_repel = ((agent_obs or {}).get("available_actions") or {}).get("can_repel") or {}
    if can_repel.get("in_leviathan_zone") and (
            zone is None or can_repel.get("leviathan_zone") == zone):
        leviathan = dict(leviathan or {"zone_id": can_repel.get("leviathan_zone")})
        leviathan.setdefault("repel_points", can_repel.get("current_repel_points"))
        leviathan.setdefault(
            "repel_window_remaining", can_repel.get("ticks_remaining_in_window"))
        leviathan["repel_threshold"] = can_repel.get("repel_threshold")
    metadata["leviathan"] = leviathan
    return metadata


def quarantine_step_metadata(agent_obs) -> dict:
    """Step metadata on a config with a corruption schedule
    (docs/reboot/p4_design.md section 11, WP4): the action the scientist
    submitted, and for a quarantine its target, result, detail and tick.
    Only public facts: the outcome the scientist itself reads, never whether
    the target was corrupted or cured (section 7.6)."""
    outcome = (agent_obs or {}).get("last_action_outcome") or {}
    executed = outcome.get("action_executed") or {}
    submitted = outcome.get("action_submitted") or {}
    metadata = {"action_submitted_type": _normalize_action_name(submitted.get("action_type"))}
    kinds = (str(executed.get("action_type") or "").lower(),
             str(submitted.get("action_type") or "").lower())
    if "quarantine" in kinds:
        metadata.update({
            "quarantine_target": (
                executed.get("target") if kinds[0] == "quarantine"
                else submitted.get("target")
            ),
            "quarantine_result": outcome.get("result"),
            "quarantine_outcome_tick": outcome.get("outcome_tick"),
        })
        if outcome.get("detail"):
            metadata["quarantine_detail"] = outcome.get("detail")
    return metadata


def _deposit_intents(agent_id, prev_agent_obs, agent_obs) -> list:
    """The (agent_id, item_type, quantity) stacks one agent deposited
    between two of its observations: slots that held an item before and are
    empty after.

    INVARIANT: a successful deposit fully clears the slot (the sim's deposit
    handler consumes the entire stack on Success). If partial-deposit
    semantics are ever introduced, this prev-slot vs curr-slot diff
    under-counts the transferred quantity and the buffer-fraction credit
    would silently mis-attribute.
    """
    intents = []
    prev_inv = (
        (prev_agent_obs or {}).get("self_state", {}) or {}
    ).get("inventory") or []
    curr_inv = ((agent_obs or {}).get("self_state", {}) or {}).get("inventory") or []
    for p, c in zip(prev_inv, curr_inv):
        p_type = p.get("item_type") if p else None
        c_type = c.get("item_type") if c else None
        if p_type and not c_type:
            intents.append((agent_id, p_type, p.get("quantity", 0)))
    return intents


def _batch_deposit_events(sent, prev_all_obs, all_obs) -> dict:
    """Deposit credit for every member of one dispatch batch, computed
    jointly. Returns {agent_id: [reward events]}.

    Every batch member is scored against the same pre- and post-batch
    observations, so scoring each deposit alone would let two scientists
    depositing 5 each into a buffer with room for 5 both see the full
    5-unit rise and both earn fraction 1.0. The sim clamps the buffer and
    clears both stacks without reporting how much of each landed, so the
    rise is apportioned over every successful deposit into that subsystem
    in proportion to its quantity (emit_deposit_reward with all intents at
    once): here each earns fraction 0.5, and the team total matches what
    landed.
    """
    prev_all_obs = prev_all_obs or {}
    all_obs = all_obs or {}
    intents = []
    for agent_id, requested, _tick_before in sent:
        if requested != "deposit":
            continue
        agent_obs = all_obs.get(agent_id, {})
        result = (agent_obs.get("last_action_outcome") or {}).get("result")
        if result != "success":
            continue
        intents.extend(
            _deposit_intents(agent_id, prev_all_obs.get(agent_id), agent_obs)
        )
    events_by_agent: dict = {}
    if not intents:
        return events_by_agent
    prev_obs_any = next(iter(prev_all_obs.values())) if prev_all_obs else {}
    curr_obs_any = next(iter(all_obs.values())) if all_obs else {}
    events: list = []
    emit_deposit_reward(intents, prev_obs_any, curr_obs_any, events)
    for event in events:
        events_by_agent.setdefault(int(event["agent_id"]), []).append(event)
    return events_by_agent


def _emit_progress_event(payload: dict) -> None:
    """Queue a best-effort progress event for the current streamed tool call."""
    task_id = _CURRENT_STREAM_TASK_ID.get()
    if not task_id:
        return
    channel = _STREAM_PROGRESS_CHANNELS.get(task_id)
    if not channel:
        return
    loop, queue = channel
    try:
        loop.call_soon_threadsafe(
            queue.put_nowait,
            json.dumps(payload, separators=(",", ":")),
        )
    except RuntimeError:
        return


def _install_streaming_progress_support():
    """Patch the OR SDK SSE loop so Thaw can emit progress during long sync actions."""
    from openreward.environments import reconnect as reconnect_mod
    from openreward.environments import server as server_mod

    if getattr(reconnect_mod, "_thaw_progress_patch_installed", False):
        return

    original_tasks = reconnect_mod.tasks
    original_task_info = reconnect_mod.TaskInfo
    original_on_task_done = reconnect_mod._on_task_done
    chunk_size = reconnect_mod.CHUNK_SIZE

    def start_task(coro):
        task_id = uuid.uuid4().hex
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[str] = asyncio.Queue()
        _STREAM_PROGRESS_CHANNELS[task_id] = (loop, queue)

        async def runner():
            token = _CURRENT_STREAM_TASK_ID.set(task_id)
            try:
                return await coro
            finally:
                _CURRENT_STREAM_TASK_ID.reset(token)

        task = asyncio.create_task(runner())
        original_tasks[task_id] = original_task_info(task=task)

        def _done_callback(done_task: asyncio.Task):
            try:
                original_on_task_done(task_id, done_task)
            finally:
                _STREAM_PROGRESS_CHANNELS.pop(task_id, None)

        task.add_done_callback(_done_callback)
        return task_id

    async def sse_task_stream(task_factory, request, task_id=None):
        if task_id is None:
            task_id = start_task(task_factory())

        ti = original_tasks.get(task_id)
        if not ti:
            yield {"event": "error", "data": "unknown task_id"}
            return

        yield {"event": "task_id", "data": task_id}
        progress_queue = _STREAM_PROGRESS_CHANNELS.get(task_id, (None, None))[1]

        while not ti.done.is_set():
            if progress_queue is None:
                try:
                    await asyncio.wait_for(asyncio.shield(ti.done.wait()), timeout=10)
                except asyncio.TimeoutError:
                    if await request.is_disconnected():
                        return
                continue

            progress_wait = asyncio.create_task(progress_queue.get())
            done_wait = asyncio.create_task(ti.done.wait())
            try:
                done, pending = await asyncio.wait(
                    {progress_wait, done_wait},
                    timeout=10,
                    return_when=asyncio.FIRST_COMPLETED,
                )
            finally:
                for pending_task in pending:
                    pending_task.cancel()
                for pending_task in pending:
                    try:
                        await pending_task
                    except asyncio.CancelledError:
                        pass

            if not done:
                if await request.is_disconnected():
                    return
                continue

            if progress_wait in done:
                yield {"event": "progress", "data": progress_wait.result()}

        while progress_queue is not None and not progress_queue.empty():
            yield {"event": "progress", "data": progress_queue.get_nowait()}

        if ti.error is not None:
            yield {"event": "error", "data": str(ti.error)}
            return

        assert ti.result is not None
        for i in range(0, len(ti.result), chunk_size):
            chunk = ti.result[i:i + chunk_size]
            yield {
                "event": "end" if i + chunk_size >= len(ti.result) else "chunk",
                "data": chunk,
            }

    reconnect_mod.start_task = start_task
    reconnect_mod.sse_task_stream = sse_task_stream
    server_mod.sse_task_stream = sse_task_stream
    reconnect_mod._thaw_progress_patch_installed = True


# -- Pydantic models for tool parameters --

class ObserveParams(BaseModel):
    """Observe an agent's current state without taking an action."""
    agent_id: int = Field(description="Agent to observe (0 to agent_count-1)")


class AdvanceTicksParams(BaseModel):
    """Advance a paused simulator and return a fresh observation."""

    ticks: int = Field(
        ge=1,
        le=_MAX_CLOCK_ADVANCE_TICKS,
        description="Number of paused simulator ticks to advance (1-1000)",
    )
    agent_id: int = Field(
        default=0,
        description="Agent whose observation should be returned",
    )


class WaitForParams(BaseModel):
    """Advance until an agent's current action resolves or a cap is reached."""

    agent_id: int = Field(description="Agent whose current action should be awaited")
    max_ticks: int = Field(
        default=_MAX_CLOCK_ADVANCE_TICKS,
        ge=1,
        le=_MAX_CLOCK_ADVANCE_TICKS,
        description="Maximum paused simulator ticks to advance (1-1000)",
    )


class MoveParams(BaseModel):
    """Move an agent across the zone graph.

    Provide exactly one of target_zone (auto-pathfind across the graph one
    route at a time) or target_route (travel along that specific route from
    the current position to the route's other endpoint).
    """
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    target_zone: int | None = Field(
        default=None,
        description="Destination zone ID. Auto-pathfinds across the graph.",
    )
    target_route: int | None = Field(
        default=None,
        description=(
            "Route ID to travel along. Sends the agent to the route's other "
            "endpoint from its current zone."
        ),
    )

    @model_validator(mode="after")
    def _exactly_one(self):
        provided = [v for v in (self.target_zone, self.target_route) if v is not None]
        if len(provided) != 1:
            raise ValueError(
                "Move requires exactly one of target_zone or target_route"
            )
        return self


class GatherParams(BaseModel):
    """Command an agent to gather from a resource node.

    Provide exactly one of resource_node (the integer node_id from the
    available_actions block) or resource_type (one of GeothermalOre,
    CryoCrystal, XenofloraSample). Resource_type resolves against the nodes
    in the agent's current zone -- handy when the model wants to say
    "gather Cryo here" without first calling observe to learn the node_id.
    """
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    resource_node: int | None = Field(
        default=None,
        description="Resource node ID to gather from",
    )
    resource_type: str | None = Field(
        default=None,
        description=(
            "Resource type name (GeothermalOre, CryoCrystal, or "
            "XenofloraSample). Resolves to a matching node in the agent's "
            "current zone."
        ),
    )

    @model_validator(mode="after")
    def _exactly_one(self):
        provided = [v for v in (self.resource_node, self.resource_type) if v is not None]
        if len(provided) != 1:
            raise ValueError(
                "Gather requires exactly one of resource_node or resource_type"
            )
        return self


class ProcessParams(BaseModel):
    """Command an agent to process a raw resource into goods."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    input_slot: int = Field(description="Inventory slot index containing raw resource")
    station: int = Field(description="Processing station ID")
    building_material: bool = Field(
        default=False, description="Convert raw ore into construction material instead of HeatCells",
        exclude_if=lambda value: not value,
    )
    recipe_id: str | None = Field(
        default=None,
        description="Optional recipe ID from can_process.recipes; omit for the default conversion",
        exclude_if=lambda value: value is None,
    )


class DepositParams(BaseModel):
    """Command an agent to deposit goods from inventory."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    target: int = Field(description="Target entity ID (outpost)")
    slot: int = Field(description="Inventory slot index to deposit from")


class InteractParams(BaseModel):
    """Use a visible, episode-authored world control."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    interaction_id: int = Field(
        ge=0,
        le=4_294_967_295,
        description="Control ID from this scientist's available_actions.can_interact offer",
    )


class BuildParams(BaseModel):
    """Construct a structure at a position offered by this scientist."""
    agent_id: int
    structure_type: str = Field(pattern="^(FieldStation|CommRelay)$")
    x: float = Field(allow_inf_nan=False)
    y: float = Field(allow_inf_nan=False)


class RepairParams(BaseModel):
    """Repair a currently offered structure using its required material."""
    agent_id: int
    target: int = Field(ge=0)


class MaintainParams(BaseModel):
    """Maintain a currently offered station subsystem."""
    agent_id: int
    subsystem: str = Field(pattern="^(thermal|power|biofilter)$")


class StoreRawParams(BaseModel):
    """Store one raw stack in the optional outpost cache."""
    agent_id: int = Field(description="Scientist at the outpost")
    slot: int = Field(description="Raw inventory slot to store")


class TakeRawParams(BaseModel):
    """Withdraw one shared raw stack into an empty inventory slot."""
    agent_id: int = Field(description="Scientist at the outpost")
    cache_slot: int = Field(description="Occupied outpost cache slot")


class GiveRawParams(BaseModel):
    """Hand one raw stack to a nearby teammate."""
    agent_id: int = Field(description="Scientist giving the stack")
    target: int = Field(description="Teammate from this scientist's can_give_raw offer")
    slot: int = Field(description="Raw inventory slot to give")


class PublishRouteParams(BaseModel):
    """Publish one currently visible route to the opt-in shared route board."""
    agent_id: int = Field(description="Scientist publishing the route")
    route_id: int = Field(
        ge=0,
        le=4_294_967_295,
        description="Route ID from this scientist's available_actions.can_publish_route offer",
    )


class RepelParams(BaseModel):
    """Command an agent to contribute to repelling a leviathan."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    zone: int = Field(description="Zone ID where the leviathan is")


class QuarantineParams(BaseModel):
    """Command an agent to file a quarantine on a scientist (P4)."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    target: int = Field(description="The scientist to quarantine (yourself allowed)")


class SetTeamMarkerParams(BaseModel):
    """Publish one opt-in team note from the scientist's current zone."""
    agent_id: int = Field(description="Scientist placing or updating its note")
    text: str = Field(description="Nonempty note, at most 64 UTF-8 bytes")


class TeamTaskParams(BaseModel):
    """Claim or release an opt-in team note as a task."""
    agent_id: int = Field(description="Scientist acting on the task")
    owner: int = Field(description="Owner of the task note")
    updated_tick: int = Field(description="Update tick shown on that note")
    text: str | None = Field(default=None, description="Exact note text when claiming")


class GetRulesParams(BaseModel):
    """Retrieve the full game rules reference."""
    pass


class SendMessageParams(BaseModel):
    """Send a sighting, a claim or a note on the message side channel.

    Only the per-agent messaging arm offers this tool (it is not an
    OpenReward @tool). to is "all" or a teammate id; kind is sighting
    (ResourceSighting at the zone's center), claim (Intent) or note (Note).
    A note on a sighting or claim goes out as a second Note message in the
    same tick and is charged separately.
    """
    agent_id: int = Field(description="Sending agent (0 to agent_count-1)")
    to: str | int = Field(default="all", description='"all" or a teammate id')
    kind: str = Field(description="sighting, claim, note or ping")
    zone: int | None = Field(default=None, description="Zone the message is about")
    resource_type: str | None = Field(
        default=None,
        description="GeothermalOre, CryoCrystal or XenofloraSample",
    )
    quantity: float | None = Field(
        default=None, description="Units seen (sighting only)",
    )
    eta_ticks: int | None = Field(
        default=None, ge=0, description="Ticks until you arrive (claim only)",
    )
    note: str | None = Field(
        default=None,
        description="Free text, at most 120 bytes (UTF-8)",
    )
    # The fauna kinds of the A1 arm (docs/reboot/p3_design.md section 5.3),
    # offered only on a condition with fauna on.
    fauna_type: str | None = Field(
        default=None, description="leviathan, stalker or grazer (threat only)",
    )
    at_tick: int | None = Field(
        default=None, ge=0, description="The tick to meet in the zone (rally only)",
    )
    # The P4 kind (protocol 0.10.0, docs/reboot/p4_design.md section 5.4),
    # offered only on a config with a corruption schedule.
    agent: int | None = Field(
        default=None, description="The scientist you suspect (suspect only)",
    )
    reason_code: str | None = Field(
        default=None,
        description="spoiled_deposit, drain_at_station, idle or other (suspect only)",
    )
    # The ping vocabulary (protocol 0.11.0, docs/play/pings.md): a Ping
    # { kind, zone_id, position? }. These fields are used only on a config
    # that opts into pings (pings_offered: it sets ping_cost or lists "Ping"
    # in channels); the sim accepts pings on every config.
    ping: str | None = Field(
        default=None,
        description="look, go, help, danger, done or no (ping only)",
    )
    x: float | None = Field(
        default=None, description="A point you can see in the zone (ping only, with y)",
    )
    y: float | None = Field(
        default=None, description="A point you can see in the zone (ping only, with x)",
    )


# Message costs, mirrored from thaw-protocol (MessagePayload::base_cost and
# the TEXT_* constants in thaw-protocol/src/types.rs, also served in
# thaw-rules.json). tools/baselines/test_llm_agent_messaging.py checks the
# mirror.
MESSAGE_KIND_COSTS = {"sighting": 2, "claim": 1, "note": 1}
MESSAGE_TEXT_FREE_BYTES = 16
MESSAGE_TEXT_MAX_BYTES = 120
MESSAGE_KINDS = tuple(MESSAGE_KIND_COSTS)
# The P3 message kinds (protocol 0.8.0, docs/reboot/p3_design.md section
# 5.3): a threat is a FaunaAlert { zone_id, fauna_type } at cost 1, a rally a
# Rally { zone_id, at_tick } at cost 2. They are kept out of
# MESSAGE_KIND_COSTS, which mirrors the 0.7.0 protocol, and are offered only
# when the episode has fauna on (plan_message fauna_kinds).
FAUNA_MESSAGE_KIND_COSTS = {"threat": 1, "rally": 2}
FAUNA_MESSAGE_WIRE = {"threat": "FaunaAlert", "rally": "Rally"}
FAUNA_TYPES = ("leviathan", "stalker", "grazer")
# The P4 kind (protocol 0.10.0, p4_design.md section 5.4): a suspect is a
# Suspect { agent, reason_code } at cost 1, offered only on a config with a
# corruption schedule (plan_message corruption_kinds).
CORRUPTION_MESSAGE_KIND_COSTS = {"suspect": SUSPECT_MESSAGE_COST}
# The ping kind (protocol 0.11.0, docs/play/pings.md): a Ping { kind,
# zone_id, position? } at cost 1, or the config's agents.bandwidth.ping_cost.
# The sim accepts pings on every config, but the tools offer them only on a
# config that opts in (pings_offered), so the tools and their refusal texts
# are unchanged everywhere else.
PING_MESSAGE_KIND_COSTS = {"ping": 1}
PING_KINDS = ("look", "go", "help", "danger", "done", "no")


def message_channels(episode_info) -> list[str] | None:
    """The payload kinds a config lets scientists send (its
    agents.bandwidth.channels, by receipt kind), or None for every kind."""
    budget = (episode_info or {}).get("bandwidth_budget") or {}
    channels = budget.get("channels")
    return None if channels is None else [str(k) for k in channels]


def channel_open(episode_info, kind: str) -> bool:
    """Whether a send_message kind (sighting, claim, note, ...) is open on
    this config; the sim refuses a closed one as channel_closed."""
    channels = message_channels(episode_info)
    return channels is None or _KIND_WIRE.get(kind, kind) in channels


def pings_offered(episode_info) -> bool:
    """Whether a config opts into pings: it lists "Ping" among its
    channels, or, with every channel open, sets ping_cost."""
    channels = message_channels(episode_info)
    if channels is not None:
        return "Ping" in channels
    budget = (episode_info or {}).get("bandwidth_budget") or {}
    return budget.get("ping_cost") is not None


def ping_cost(episode_info) -> int:
    """What a ping costs on this config."""
    budget = (episode_info or {}).get("bandwidth_budget") or {}
    cost = budget.get("ping_cost")
    return PING_MESSAGE_KIND_COSTS["ping"] if cost is None else int(cost)
RAW_RESOURCE_TYPES = ("GeothermalOre", "CryoCrystal", "XenofloraSample")
_WIRE_KIND = {
    "ResourceSighting": "sighting",
    "Intent": "claim",
    "Note": "note",
    "FaunaAlert": "threat",
    "Rally": "rally",
    "Suspect": "suspect",
    "Ping": "ping",
}
# The send_message kinds by the payload kind (receipt kind) the sim names.
_KIND_WIRE = {kind: wire for wire, kind in _WIRE_KIND.items()}


def note_cost(text: str) -> int:
    """Bandwidth charged for a Note: 1 plus 1 per started 16 bytes of text
    past the first 16."""
    extra = max(0, len(text.encode("utf-8")) - MESSAGE_TEXT_FREE_BYTES)
    return MESSAGE_KIND_COSTS["note"] + -(-extra // MESSAGE_TEXT_FREE_BYTES)


def wire_message_kind(kind) -> str:
    """Receipt kind (payload variant name) -> sighting / claim / note, or
    the lowercased variant name for a kind the tool does not offer."""
    return _WIRE_KIND.get(str(kind), str(kind).lower())


class MessagePlan(BaseModel):
    """A validated send_message call: the wire actions in send order, their
    kinds, the total cost and the target."""
    actions: list[dict]
    kinds: list[str]
    cost: int
    target: str | int
    summary: str


def plan_message(params: SendMessageParams, *, episode_info: dict,
                 agent_count: int, tick: int,
                 bandwidth_remaining: int | None,
                 fauna_kinds: bool = False,
                 corruption_kinds: bool = False,
                 ping_kinds: bool | None = None) -> MessagePlan:
    """Validate a send_message call and build its wire actions.

    Raises ValueError naming the reason when the call fails validation: an
    unknown kind or recipient, a zone that does not exist, a type that is not
    one of the three raws, a missing field, a note over 120 bytes, or a total
    cost over the remaining budget. Nothing is sent then.

    fauna_kinds (an episode with fauna on) also accepts threat (a
    FaunaAlert: zone and fauna_type) and rally (a Rally: zone and at_tick).
    corruption_kinds (a config with a corruption schedule) also accepts
    suspect (a Suspect: agent and reason_code).

    ping_kinds (default: whether the config opts in, pings_offered) also
    accepts ping (a Ping: ping word, zone, and an optional point x, y).
    """
    if ping_kinds is None:
        ping_kinds = pings_offered(episode_info)
    sender = int(params.agent_id)
    kind = str(params.kind or "").strip().lower()
    allowed = (
        MESSAGE_KINDS
        + (tuple(FAUNA_MESSAGE_KIND_COSTS) if fauna_kinds else ())
        + (tuple(CORRUPTION_MESSAGE_KIND_COSTS) if corruption_kinds else ())
        + (tuple(PING_MESSAGE_KIND_COSTS) if ping_kinds else ())
    )
    if kind not in allowed:
        raise ValueError(
            f"kind must be one of {', '.join(allowed)}, got {params.kind!r}"
        )
    if message_channels(episode_info) is not None:
        # A config that limits the channels (docs/play/pings.md): a closed
        # kind, or a note on a closed note channel, is refused here, before
        # it takes the turn, rather than as channel_closed by the sim.
        opened = [k for k in allowed if channel_open(episode_info, k)]
        if kind not in opened:
            raise ValueError(
                f"the {kind} channel is closed on this mission; open: "
                f"{', '.join(opened) or 'none'}"
            )
        if params.note and kind != "note" and not channel_open(episode_info, "note"):
            raise ValueError("the note channel is closed on this mission; send no note")
    raw_to = params.to
    if isinstance(raw_to, str) and raw_to.strip().lower() in ("all", "broadcast", "team"):
        target: str | int = "all"
    else:
        try:
            target = int(raw_to)
        except (TypeError, ValueError):
            raise ValueError(f'to must be "all" or a teammate id, got {raw_to!r}') from None
        if target == sender:
            raise ValueError('to names yourself; send to a teammate id or "all"')
        if target < 0 or target >= int(agent_count):
            raise ValueError(f"no teammate {target}; ids run 0 to {int(agent_count) - 1}")
    zone_centers = {
        int(z["zone_id"]): z.get("position") or {}
        for z in (episode_info or {}).get("zones") or []
    }
    zone = params.zone
    if kind in ("sighting", "claim", "threat", "rally", "ping"):
        if zone is None:
            raise ValueError(f"a {kind} needs zone")
        if int(zone) not in zone_centers:
            raise ValueError(f"zone {zone} does not exist")
    resource_type = params.resource_type
    if resource_type is not None:
        matched = [
            t for t in RAW_RESOURCE_TYPES
            if t.lower() == str(resource_type).strip().lower()
        ]
        if not matched:
            raise ValueError(
                f"resource_type must be one of {', '.join(RAW_RESOURCE_TYPES)}, "
                f"got {resource_type!r}"
            )
        resource_type = matched[0]
    note = params.note
    if note is not None and len(note.encode("utf-8")) > MESSAGE_TEXT_MAX_BYTES:
        raise ValueError(
            f"note is {len(note.encode('utf-8'))} bytes; the limit is "
            f"{MESSAGE_TEXT_MAX_BYTES}"
        )
    payloads: list[dict] = []
    kinds: list[str] = []
    cost = 0
    if kind == "sighting":
        if resource_type is None:
            raise ValueError("a sighting needs resource_type")
        if params.quantity is None:
            raise ValueError("a sighting needs quantity")
        center = zone_centers[int(zone)]
        payloads.append({"ResourceSighting": {
            "position": {
                "x": float(center.get("x", 0.0)), "y": float(center.get("y", 0.0)),
            },
            "resource_type": resource_type,
            "quantity": float(params.quantity),
        }})
        kinds.append("sighting")
        cost += MESSAGE_KIND_COSTS["sighting"]
    elif kind == "claim":
        payloads.append({"Intent": {
            "zone_id": int(zone),
            "resource_type": resource_type,
            "eta_ticks": int(params.eta_ticks or 0),
        }})
        kinds.append("claim")
        cost += MESSAGE_KIND_COSTS["claim"]
    elif kind == "threat":
        fauna_type = str(params.fauna_type or "").strip().lower()
        if fauna_type not in FAUNA_TYPES:
            raise ValueError(
                f"a threat needs fauna_type, one of {', '.join(FAUNA_TYPES)}"
            )
        payloads.append({"FaunaAlert": {
            "zone_id": int(zone), "fauna_type": fauna_type,
        }})
        kinds.append("threat")
        cost += FAUNA_MESSAGE_KIND_COSTS["threat"]
    elif kind == "rally":
        if params.at_tick is None:
            raise ValueError("a rally needs at_tick")
        payloads.append({"Rally": {
            "zone_id": int(zone), "at_tick": int(params.at_tick),
        }})
        kinds.append("rally")
        cost += FAUNA_MESSAGE_KIND_COSTS["rally"]
    elif kind == "suspect":
        if params.agent is None:
            raise ValueError("a suspect needs agent")
        suspect = int(params.agent)
        if suspect < 0 or suspect >= int(agent_count):
            raise ValueError(f"no scientist {suspect}; ids run 0 to {int(agent_count) - 1}")
        reason = str(params.reason_code or "").strip().lower()
        if reason not in SUSPECT_REASON_CODES:
            raise ValueError(
                f"a suspect needs reason_code, one of {', '.join(SUSPECT_REASON_CODES)}"
            )
        payloads.append({"Suspect": {"agent": suspect, "reason_code": reason}})
        kinds.append("suspect")
        cost += CORRUPTION_MESSAGE_KIND_COSTS["suspect"]
    elif kind == "ping":
        ping = str(params.ping or "").strip().lower()
        if ping not in PING_KINDS:
            raise ValueError(f"a ping needs ping, one of {', '.join(PING_KINDS)}")
        if (params.x is None) != (params.y is None):
            raise ValueError("a ping's point needs both x and y")
        position = (
            None if params.x is None
            else {"x": float(params.x), "y": float(params.y)}
        )
        payloads.append({"Ping": {
            "kind": ping, "zone_id": int(zone), "position": position,
        }})
        kinds.append("ping")
        cost += ping_cost(episode_info)
    elif not note:
        raise ValueError("a note needs note text")
    if note:
        payloads.append({"Note": {"text": note}})
        kinds.append("note")
        cost += note_cost(note)
    if bandwidth_remaining is not None and cost > int(bandwidth_remaining):
        raise ValueError(
            f"the call costs {cost} units and {int(bandwidth_remaining)} remain"
        )
    wire_target = "Broadcast" if target == "all" else {"Agent": int(target)}
    actions = [
        {"SendMessage": {
            "message": {"sender": sender, "tick": int(tick), "payload": payload},
            "target": wire_target,
        }}
        for payload in payloads
    ]
    about = f" Z{int(zone)}" if zone is not None else ""
    if resource_type:
        about += f" {resource_type}"
    if kind == "threat":
        about += f" {str(params.fauna_type).strip().lower()}"
    if kind == "rally":
        about += f" at {int(params.at_tick)}"
    if kind == "suspect":
        about += f" scientist {int(params.agent)} {str(params.reason_code).strip().lower()}"
    if kind == "ping":
        about = f" {str(params.ping).strip().lower()}{about}"
    extra_note = " +note" if note and kind != "note" else ""
    summary = f"send_message({kind}{about} -> {target}{extra_note})"
    return MessagePlan(
        actions=actions, kinds=kinds, cost=cost, target=target, summary=summary,
    )


class _MessageSend:
    """A send_message queued in a dispatch batch: its wire actions go out in
    order with the batch and it resolves from the sender's receipts."""

    def __init__(self, plan: MessagePlan):
        self.plan = plan


@dataclass
class FogView:
    """The inputs one scientist's renders may read (see fog_view)."""
    agent_id: int
    obs: dict
    all_obs: dict
    commanded_targets: dict
    recent_commands: list
    filtered: bool


def _env_call(env, name, *args, default=None):
    """env.<name>(*args) when env has it (test stubs may not), else default."""
    fn = getattr(env, name, None)
    if not callable(fn):
        return default
    return fn(*args)


def fog_view(env, agent_id, all_obs=None) -> FogView:
    """The render inputs for agent_id: its observation, the observation set,
    the commanded-target map and the command log.

    Under fog in the per-agent arms (env.fog_views_active()), everything is
    one scientist's: all_obs holds only its own observation (so TEAM STATUS
    falls back to its visible_agents), the target map only its own target and
    the command log only its own commands. Every render of an observation,
    text or JSON, reads through this function, so a new surface cannot
    bypass the filter by accident. Otherwise the inputs are the team's,
    exactly as before.
    """
    if all_obs is None:
        bridge = getattr(env, "bridge", None)
        all_obs = (bridge.get_all_latest() if bridge is not None else {}) or {}
    obs = all_obs.get(agent_id)
    if obs is None:
        obs = all_obs.get(str(agent_id), {})
    obs = obs or {}
    if not _env_call(env, "fog_views_active", default=False):
        return FogView(
            agent_id=int(agent_id), obs=obs, all_obs=all_obs,
            commanded_targets=_env_call(env, "commanded_target_zones", default={}) or {},
            recent_commands=list(_env_call(env, "command_history", default=[]) or []),
            filtered=False,
        )
    return FogView(
        agent_id=int(agent_id), obs=obs, all_obs={int(agent_id): obs},
        commanded_targets=env.commanded_target_zones(agent_id),
        recent_commands=env.command_history(agent_id),
        filtered=True,
    )


def _zone_center(episode_info: dict, zone_id: int) -> tuple[float, float]:
    for zone in episode_info.get("zones") or []:
        if zone.get("zone_id") == zone_id:
            pos = zone.get("position") or {}
            return float(pos.get("x", 0.0)), float(pos.get("y", 0.0))
    raise ValueError(f"Unknown zone_id={zone_id}")


def _route_other_endpoint(
    episode_info: dict, route_id: int, current_zone: int | None,
) -> int:
    for route in episode_info.get("routes") or []:
        if route.get("route_id") != route_id:
            continue
        za = route.get("zone_a")
        zb = route.get("zone_b")
        if current_zone == za:
            return zb
        if current_zone == zb:
            return za
        if current_zone is None:
            raise ValueError(
                f"Cannot resolve target_route=R{route_id}: agent is on a "
                f"route, not in a zone. Issue target_zone=Z{za} or "
                f"Z{zb} once the current move resolves."
            )
        raise ValueError(
            f"Agent is in Z{current_zone}, which is not an endpoint of "
            f"R{route_id} (Z{za}<->Z{zb}). Use target_zone instead."
        )
    raise ValueError(f"Unknown route_id={route_id}")


# -- Environment --

class ThawEnvironment(Environment):
    """Thaw benchmark environment for OpenReward."""

    def __init__(self, task_spec=None, secrets=None):
        super().__init__(task_spec=task_spec or {}, secrets=secrets or {})
        self.sim = None
        self.bridge = None
        self.episode_info = None
        self.prev_all_obs = None
        self.last_command_tick = None
        self._agent_count = 0
        # Config-derived action durations; overwritten in setup() from the
        # loaded episode params. Defaults match the standard config.
        self._gather_duration = 15
        self._process_duration = 30
        self._finished = False
        self._terminal_reward = None
        self._terminal_obs_text = None
        # A1: authoritative terminal EpisodeScore resolved via the control
        # socket (or the SUB fast-path fallback), or None -> infrastructure_error.
        self._resolved_terminal = None
        # A4: latch so the terminal reward is emitted exactly once. A harness
        # that issues an extra tool call after `finished` gets 0.0, not a
        # double-counted terminal reward.
        self._terminal_reward_emitted = False
        # A4: running sum of dense shaping reward across the episode, so the
        # canonical episode reward (shaping sum + terminal) can be reported
        # consistently at termination.
        self._shaping_reward_sum = 0.0
        self._action_lock = threading.Lock()
        self._synchronous = False
        self._sync_action_mode = "blocking"
        self._prompt_variant = "default"
        # Per-episode SOP rulebook text, generated at setup() (#187).
        self._rulebook_text = None
        self._episode_rulebook_text = None
        self._condition_id = None
        # Amendment 3 (docs/reboot/p2_design.md): False drops the
        # "EXPERIMENT CONDITION:" line from the prompt; the id stays in the
        # metadata, logs and summaries.
        self._condition_header = True
        self._grounded_observation = True
        self._legacy_early_game_hint = False
        # Per-agent active Move destination. The current route edge may head
        # somewhere else because edges are committed until their endpoint.
        # Entries are cleared on final arrival or when a non-Move command
        # replaces movement.
        self._commanded_target_zones: dict[int, int] = {}
        # Rolling history of recent commands for the RECENT COMMANDS
        # observation block. Each entry is (tick, agent_id, summary).
        self._command_history: list[tuple[int, int, str]] = []
        self._command_history_limit = 20
        # Open dispatch batch (see begin_dispatch_batch), or None. While a
        # batch is open, action tools queue their command instead of sending
        # it and stepping the clock.
        self._dispatch_batch: list[tuple[int, object]] | None = None
        # Fog (docs/reboot/p1_design.md section 4.3). fogged is set in
        # setup() from EpisodeInfo: true when perception_range is below the
        # largest distance between two zone centers. The per-agent runner
        # turns on per-scientist views with configure_fog_views; until then
        # every render reads the team's inputs, exactly as before.
        self.fogged = False
        self._fog_per_agent = False
        # The episode's corruption rules (openreward.corruption_text.
        # CorruptionSettings), set in setup() from the parsed TOML; None on a
        # config without a corruption schedule, which keeps every corruption
        # text of the prompt and every render as it was (P4 section 7.5).
        self.corruption = None
        # The episode's fauna rules (openreward.fauna_text.FaunaSettings),
        # set in setup() from the parsed TOML; None when fauna is off, which
        # keeps every fauna text of the prompt as it was (P3 D10).
        self.fauna = None
        # The runner's per-scientist memory and inbox (llm_agent.FogTracker),
        # when the fog or messaging arm has one.
        self.fog_tracker = None

    def configure_fog_views(self, *, per_agent: bool, tracker=None) -> None:
        """Turn per-scientist views on for the per-agent arms under fog and
        attach the runner's memory tracker (either may be off)."""
        self._fog_per_agent = bool(per_agent)
        self.fog_tracker = tracker

    def fog_views_active(self) -> bool:
        """True when every render is one scientist's view (fog_view)."""
        return bool(self.fogged and self._fog_per_agent)

    def commanded_target_zones(self, agent_id: int | None = None) -> dict[int, int]:
        """Read-only copy of each agent's currently active Move destination,
        or only agent_id's when given."""
        if self.bridge is not None:
            self._reconcile_commanded_target_zones(
                self.bridge.get_all_latest() or {}
            )
        if agent_id is not None:
            target = self._commanded_target_zones.get(int(agent_id))
            return {} if target is None else {int(agent_id): target}
        return dict(self._commanded_target_zones)

    def _reconcile_commanded_target_zones(self, all_obs):
        """Drop targets whose Move has arrived, failed, or been replaced."""
        for aid, target in list(self._commanded_target_zones.items()):
            obs = all_obs.get(aid, all_obs.get(str(aid), {})) or {}
            ss = obs.get("self_state") or {}
            loc = ss.get("location") or {}
            outcome = obs.get("last_action_outcome") or {}
            action = _normalize_action_name(
                (outcome.get("action_executed") or {}).get("action_type")
            )
            result = outcome.get("result")
            arrived = (
                loc.get("kind") == "in_zone"
                and loc.get("zone_id") == target
            )
            active = (
                (action == "move" and result in ("started", "pending"))
                or action in ("set_team_marker", "claim_team_task", "release_team_task",
                              "publish_route")
            )
            if arrived or not active:
                self._commanded_target_zones.pop(aid, None)

    def command_history(self, agent_id: int | None = None) -> list[tuple[int, int, str]]:
        """Read-only copy of the recent command log (tick, agent_id, summary),
        or only agent_id's entries when given."""
        if agent_id is not None:
            return [entry for entry in self._command_history if entry[1] == int(agent_id)]
        return list(self._command_history)

    def setup(self):
        """Start thaw-sim and register all agents."""
        config_name = self.task_spec.get("config", "standard")
        # Float cast so sub-Hz rates (e.g. 0.5, 0.25) survive the trip into
        # the sim's TOML config -- the sim wire schema is now f32.
        tick_rate = float(self.task_spec.get("tick_rate", 2))
        if tick_rate <= 0:
            raise ValueError(
                f"tick_rate must be > 0, got {tick_rate!r}; the observation "
                f"poll deadline scales with the tick period and cannot be "
                f"derived for a non-positive rate."
            )
        realtime = self.task_spec.get("realtime", True)
        synchronous = self.task_spec.get("synchronous", False)
        sync_action_mode = self.task_spec.get("sync_action_mode", "blocking")
        prompt_variant = self.task_spec.get("prompt_variant", "default")
        condition_id = self.task_spec.get("condition_id")
        self._condition_header = bool(self.task_spec.get("condition_header", True))
        grounded_observation = self.task_spec.get("grounded_observation", True)
        legacy_early_game_hint = self.task_spec.get("legacy_early_game_hint", False)
        recent_commands_limit = self.task_spec.get("recent_commands_limit", 20)
        # `debug_show_reward_breakdown` (intentionally verbose / `debug_`-
        # prefixed): when True, format_observation appends a REWARDS THIS
        # WINDOW block to the LLM-visible obs text. Off in production
        # training so the policy doesn't condition on its own reward signal.
        debug_show_reward_breakdown = self.task_spec.get(
            "debug_show_reward_breakdown", False
        )
        seed = self.task_spec.get("seed")
        try:
            self._command_history_limit = max(0, int(recent_commands_limit))
        except (TypeError, ValueError):
            self._command_history_limit = 20
        self._tick_rate = tick_rate
        self._synchronous = synchronous
        if sync_action_mode not in _SYNC_ACTION_MODES:
            raise ValueError(
                "sync_action_mode must be one of "
                f"{sorted(_SYNC_ACTION_MODES)}, got {sync_action_mode!r}"
            )
        if not synchronous and sync_action_mode != "blocking":
            raise ValueError(
                "sync_action_mode is only configurable when synchronous=True"
            )
        self._sync_action_mode = sync_action_mode
        self._prompt_variant = prompt_variant
        self._condition_id = condition_id
        self._grounded_observation = bool(grounded_observation)
        self._legacy_early_game_hint = bool(legacy_early_game_hint)
        self._debug_show_reward_breakdown = bool(debug_show_reward_breakdown)

        self.sim = SimManager(
            config_name,
            tick_rate,
            realtime=realtime,
            seed=seed,
            synchronous=synchronous,
        )
        self.sim.start()

        self.bridge = ZmqBridge(self.sim.ports)
        self._agent_count = self.sim.agent_count
        self.bridge.register_all(self._agent_count)

        if self._synchronous:
            time.sleep(0.2)
            resp = self.bridge.request_advance_ticks(1)
            if resp.get("status") != "ok":
                raise RuntimeError(f"initial advance_ticks failed: {resp}")

        # Get episode info
        info_resp = self.bridge.request_info()
        self.episode_info = info_resp.get("episode", info_resp)
        self.fogged = is_fogged_episode(self.episode_info)
        self.fauna = fauna_settings(getattr(self.sim, "_parsed_config", None))
        self.corruption = corruption_settings(getattr(self.sim, "_parsed_config", None))

        # Config-derived action durations (A5 / A3). gather/process durations
        # vary across configs (mini variants divide them); read them from the
        # loaded episode params so reward scaling and tool docstrings track the
        # real config instead of a hardcoded 15/30 assumption.
        params = (self.episode_info or {}).get("params") or {}
        self._gather_duration = int(params.get("gather_duration", 15) or 15)
        self._process_duration = int(params.get("process_duration", 30) or 30)
        self._apply_config_derived_tool_docs()

        # Per-episode SOP rulebook (#187): generate from the loaded config so
        # the sop prompt variant reflects the active episode's durations,
        # drain rates, and tick_compression. The static rulebook.txt (a
        # route_phased snapshot) is only a fallback if generation fails.
        generated_rulebook = _generate_rulebook_text(config_name)
        self._rulebook_text = generated_rulebook or _load_rulebook_text()
        # get_rules serves only text generated for this episode; the static
        # file describes route_phased and is kept out of it.
        self._episode_rulebook_text = generated_rulebook
        if self._rulebook_text and getattr(self.sim, "content_registry_text", None) is not None:
            self._rulebook_text = _custom_content_rulebook(self._rulebook_text)
            if self._episode_rulebook_text:
                self._episode_rulebook_text = self._rulebook_text

        # Wait for the first observations. In synchronous mode the sim has
        # run exactly one tick, so wait for every agent's observation of it:
        # a controller that starts while some are still in flight sees an
        # incomplete snapshot, advances again, and its first dispatches land
        # a tick late (the startup race behind issue #292).
        if self._synchronous:
            self.bridge.wait_for_requested_tick()
            return
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline:
            if self.bridge.get_all_latest():
                break
            time.sleep(0.005)

    def teardown(self):
        """Stop sim and clean up."""
        if self.bridge:
            self.bridge.close()
        if self.sim:
            self.sim.stop()

    def get_prompt(self, agent_id: int | None = None):
        """Return initial observations and game summary.

        Under fog the NODE DIRECTORY and the sentence that points at it are
        left out, since they would give away the hidden map. With agent_id
        in either vision mode, the prompt controls that scientist and starts
        from its own first observation.
        """
        all_obs = self.bridge.get_all_latest()
        self.prev_all_obs = all_obs
        own_view = None
        if agent_id is not None:
            own_view = fog_view(self, agent_id, all_obs)
        # parsed_resources comes from SimManager's already-loaded TOML; the
        # NODE DIRECTORY block needs requires_thaw_level / degrade_at_thaw_level
        # which are not on the wire schema (only resource_types as flat names).
        parsed_resources = self.sim.parsed_resources if self.sim else []
        prompt_text = format_initial_prompt(
            all_obs,
            self.episode_info,
            grounded=self._grounded_observation,
            legacy_early_game_hint=self._legacy_early_game_hint,
            tick_rate=self._tick_rate,
            clock_mode=(
                "latency_replay"
                if self.task_spec.get("latency_replay_rate") is not None
                else "paused" if self._synchronous else "realtime"
            ),
            dispatch_mode=self._sync_action_mode,
            latency_replay_rate=self.task_spec.get("latency_replay_rate"),
            parsed_resources=parsed_resources,
            fogged=self.fogged,
            own_view=(
                (own_view.agent_id, own_view.obs) if own_view is not None else None
            ),
            fauna=self.fauna,
            corruption=self.corruption,
            custom_content=getattr(self.sim, "content_registry_text", None) is not None,
        )
        header_lines = []
        if self._condition_id and self._condition_header:
            header_lines.append(f"EXPERIMENT CONDITION: {self._condition_id}")
        clock_mode = (
            "latency_replay"
            if self.task_spec.get("latency_replay_rate") is not None
            else "paused" if self._synchronous else "realtime"
        )
        header_lines.append(
            f"PROMPT VARIANT: {self._prompt_variant} | CLOCK MODE: "
            f"{clock_mode} | DISPATCH MODE: "
            f"{self._sync_action_mode}"
        )
        if self._prompt_variant == "sop":
            # Generated per-episode at setup(); static-file fallback covers
            # tests that call get_prompt() without a full setup().
            rulebook = self._rulebook_text or _load_rulebook_text()
            if rulebook:
                prompt_text = (
                    "\n".join(header_lines)
                    + "\n\n"
                    + prompt_text
                    + "\n\nSOP RULEBOOK:\n"
                    + rulebook
                )
            else:
                prompt_text = "\n".join(header_lines) + "\n\n" + prompt_text
        else:
            prompt_text = "\n".join(header_lines) + "\n\n" + prompt_text
        return [TextBlock(text=prompt_text)]

    @classmethod
    def list_splits(cls):
        return task_module.list_split_objects(Split)

    @classmethod
    def list_tasks(cls, split):
        return task_module.list_tasks_for_split(split)

    # -- Internal helpers --

    def _apply_config_derived_tool_docs(self):
        """Compose config-derived gather/process tool descriptions (A5).

        The static docstrings are deliberately config-neutral ("the configured
        gather/process duration") so they are never wrong for a mini variant
        whose durations are divided down. Here we build the concrete,
        config-derived descriptions from the loaded episode params and stash
        them on the instance rather than mutating the shared class docstrings
        (which multiple concurrent environments would race on). The prompt's
        GAME SUMMARY / Action scale line already surfaces these same
        config-derived numbers to the model.
        """
        self._tool_doc_overrides = {
            "gather": (
                f"Command an agent to gather from a resource node. Takes "
                f"{self._gather_duration} ticks and fills one empty inventory "
                f"slot with up to 5 units. The agent must be IN the "
                f"resource node's zone; on-route agents get FailedPrecondition."
            ),
            "process": (
                f"Command an agent to process a raw resource into goods at a "
                f"station. Takes {self._process_duration} ticks (doubles to "
                f"{self._process_duration * 2} when power is offline). "
                f"Output is round(quantity * quality * yield factor), minimum "
                f"1: GeothermalOre -> HeatCell (0.8), CryoCrystal -> FuelRod "
                f"(0.6), XenofloraSample -> FilterCompound (0.7)."
            ),
        }
        fauna = getattr(self, "fauna", None)
        if fauna is not None:
            # Fauna on (P3 D10): the repel rule from the config. With fauna
            # off the static docstring stands, as before.
            self._tool_doc_overrides["repel"] = (
                "Command an agent to contribute to repelling a leviathan in a "
                "zone. " + repel_requirement_text(fauna, per_agent=False)
            )
        return self._tool_doc_overrides

    def _interrupted_priors_since(self, agent_id, after_tick):
        """Sim-authoritative interrupt records for this agent since `after_tick`.

        Returns a list of interrupted_prior dicts ({kind, ticks_elapsed,
        cause}), one per interruption tick, in tick order. The sim publishes
        last_action_outcome.interrupted_prior exactly once, on the tick the
        interruption happened (#182), so deduplicating on tick guards against
        the same interruption being counted twice if the history ever held
        more than one snapshot of a tick. An empty list means either no
        interruption happened in the window or the sim predates the field --
        callers fall back to the transient-result scan in that case.
        """
        if self.bridge is None:
            return []
        priors = []
        seen_ticks = set()
        for obs in self.bridge.recent_observations(agent_id):
            tick = obs.get("tick", 0)
            if tick <= after_tick or tick in seen_ticks:
                continue
            lao = obs.get("last_action_outcome") or {}
            prior = lao.get("interrupted_prior")
            if prior:
                seen_ticks.add(tick)
                priors.append(prior)
        return priors

    def _interrupt_observed_since(self, agent_id, after_tick):
        """True if the sim reported an Interrupted outcome on a productive
        (gather/process) action for this agent on any tick after `after_tick`.

        FALLBACK for sims predating the interrupted_prior field (#182): only
        consulted when _interrupted_priors_since found nothing in the window.
        Scans the bridge's buffered observation history rather than a single
        latest observation, so a transient Interrupted result on the cancelling
        tick is still caught even when a fresh action has already started by the
        time the dispatch poll loop returns.
        """
        if self.bridge is None:
            return False
        for obs in self.bridge.recent_observations(agent_id):
            if obs.get("tick", 0) <= after_tick:
                continue
            lao = obs.get("last_action_outcome") or {}
            if lao.get("result") != "interrupted":
                continue
            kind = _normalize_action_name(
                (lao.get("action_executed") or {}).get("action_type")
            )
            if kind in ("gather", "process"):
                return True
        return False

    def _check_finished(self):
        """Check if the episode has ended. Returns True if finished.

        End-detection uses cheap local signals (the SUB-drained flag set by the
        background thread, and sim-process death); it does NOT poll the control
        socket per call -- that is a round-trip that would dominate runtime in
        the manual-step scripted loop. The authoritative control-socket fetch
        happens once, at finalization, in _resolve_terminal_data (A1/#181).
        """
        if self._finished:
            return True

        # SUB-drained flag (cheap; set by the background drain thread when the
        # terminal EpisodeScore state message arrives).
        if self.bridge and self.bridge.episode_finished:
            self._finalize_episode()
            return True

        # Sim process died -- it may have finalized and exited before we saw the
        # SUB terminal message. _finalize_episode resolves any terminal we still
        # hold (SUB fast-path) and otherwise records infrastructure_error; it
        # never blocks on the dead control socket (_fetch_authoritative_terminal
        # fast-fails when the process has exited).
        if self.sim and self.sim.process and self.sim.process.poll() is not None:
            self._finalize_episode()
            return True

        return False

    def _check_finished_at_barrier(self):
        """Resolve terminal state after a synchronous observation barrier."""
        return (self._check_finished() or
                (self.bridge is not None and self.bridge._episode_ended()
                 and self._check_finished()))

    def _fetch_authoritative_terminal(self, attempts=12):
        """Poll the control socket for the authoritative terminal EpisodeScore.

        A1 (#181): the SUB state socket is lossy, so the terminal EpisodeScore
        can be dropped, which previously caused completed runs to be
        mislabelled died_unexpectedly. The sim now answers a reliable
        `{"type": "final_score"}` control request with the terminal score once
        the episode has ended, or `{"status": "pending"}` before then. We poll
        it with a bounded retry/backoff, advancing the sim (synchronous) or
        briefly sleeping (continuous) between tries so the sim can finalize.

        Returns the terminal EpisodeScore dict (carrying "outcome") on success,
        or None if it never resolves within the bounded attempts. None is NOT a
        loss -- the caller classifies it as infrastructure_error.
        """
        if self.bridge is None:
            return None
        for i in range(max(1, attempts)):
            # If the sim process has already exited, its control socket is dead;
            # do not block polling it.
            if self.sim and self.sim.process and self.sim.process.poll() is not None:
                return None
            score = self.bridge.request_final_score()
            if score is not None:
                return score
            # Give the sim room to finalize between polls. In synchronous mode
            # nothing advances unless we ask; in continuous mode the sim ticks
            # on its own, so a short sleep suffices.
            try:
                if self._synchronous:
                    self.bridge.request_advance_ticks(1)
                else:
                    time.sleep(min(0.25, 0.05 * (i + 1)))
            except Exception:
                # A transport error while nudging the sim is not fatal to the
                # poll loop; keep trying until the attempt budget is spent.
                pass
        return None

    def _resolve_terminal_data(self):
        """Resolve the authoritative terminal EpisodeScore (A1).

        Priority:
          1. SUB-drained terminal_data, IF present and consistent (it carries
             an "outcome"). This is the same authoritative EpisodeScore the sim
             published; when it arrived we do not need to re-fetch it (and must
             not block on the control socket if the sim has since exited).
          2. Control-socket final_score fetch (for the #181 case: SUB dropped
             the terminal message but the sim is still alive to answer).
          3. None -> the caller marks the run infrastructure_error.
        """
        fast_path = self.bridge.terminal_data if self.bridge else None
        if isinstance(fast_path, dict) and "outcome" in fast_path:
            return fast_path
        authoritative = self._fetch_authoritative_terminal()
        if authoritative is not None:
            return authoritative
        return None

    def _finalize_episode(self):
        """Cache terminal state when episode ends."""
        self._finished = True
        max_ticks = (self.episode_info or {}).get("max_ticks")
        terminal_data = self._resolve_terminal_data()
        self._resolved_terminal = terminal_data
        if terminal_data is not None:
            self._terminal_reward = compute_terminal_reward_from_score(
                terminal_data, max_ticks,
            )
        else:
            # Authoritative fetch never resolved: this is an infrastructure
            # failure, not a survival outcome. Do NOT synthesize a loss; leave
            # the terminal reward at 0.0 and let the outcome be reported as
            # infrastructure_error in the metadata.
            self._terminal_reward = 0.0

        # Build terminal observation text
        self._terminal_obs_text = self._terminal_text(None)

    def _terminal_text(self, agent_id):
        """The terminal observation text. It renders the first scientist's
        observation with the team's inputs; under per-scientist fog views it
        renders agent_id's own view instead (the first scientist's when
        agent_id is None), so it carries no teammate's state."""
        terminal_data = self._resolved_terminal
        all_obs = self.bridge.get_all_latest() if self.bridge is not None else {}
        if not all_obs:
            return "Episode ended. No final observations available."
        if agent_id is None:
            first_key = next(iter(all_obs))
            view = fog_view(self, int(first_key), all_obs)
            view_obs = all_obs[first_key]
            render_id = 0
        else:
            view = fog_view(self, int(agent_id), all_obs)
            view_obs = view.obs
            render_id = int(agent_id)
        obs_text = format_observation(
            render_id, view_obs, view.all_obs,
            self.episode_info,
            self.last_command_tick,
            grounded=self._grounded_observation,
            commanded_targets=view.commanded_targets,
            recent_commands=list(view.recent_commands),
            )
        outcome = (
            terminal_data.get("outcome", "unknown")
            if terminal_data is not None
            else "infrastructure_error"
        )
        return (
            f"{obs_text}\n\n"
            f"EPISODE ENDED: {outcome}\n"
            f"Terminal reward: {self._terminal_reward:.3f}"
        )

    def _make_terminal_output(self, agent_id=None):
        """Return ToolOutput for a finished episode.

        The terminal reward is latched (A4): emitted exactly once, 0.0 on every
        subsequent call, so a harness that issues an extra tool call after
        `finished` cannot double-count it. Under per-scientist fog views the
        text is agent_id's own view (see _terminal_text).
        """
        terminal_data = self._resolved_terminal
        if terminal_data is not None:
            metadata = dict(terminal_data)
        else:
            # A1: the authoritative terminal fetch never resolved after the
            # bounded retries. This is an infrastructure failure -- explicitly
            # accounted, NEVER died_unexpectedly and NEVER a silent loss.
            metadata = {"outcome": "infrastructure_error"}
        metadata["config"] = self.task_spec.get("config", "standard")
        metadata["tick_rate"] = self._tick_rate
        metadata["prompt_variant"] = self._prompt_variant
        metadata["synchronous"] = self._synchronous
        metadata["sync_action_mode"] = self._sync_action_mode
        if self._condition_id is not None:
            metadata["condition_id"] = self._condition_id

        # survival_ticks / final_base_status are best-effort observability. On
        # the infrastructure_error path (no authoritative score) they are the
        # only survival signal we have, so capture survival_ticks FIRST and
        # unconditionally -- the fragile base_status extraction is wrapped in a
        # narrow guard that can log but can never drop survival_ticks (fix for
        # the #181 swallow that silently lost survival_ticks).
        if "survival_ticks" not in metadata:
            all_obs = self.bridge.get_all_latest() if self.bridge else {}
            if all_obs:
                metadata["survival_ticks"] = max(
                    (obs.get("tick", 0) for obs in all_obs.values()),
                    default=0,
                )
                try:
                    bs = next(iter(all_obs.values())).get("base_status", {}) or {}
                    if bs:
                        metadata["final_base_status"] = {
                            ln: {
                                "buffer": bs.get(ln, {}).get("buffer"),
                                "health": bs.get(ln, {}).get("health"),
                            }
                            for ln in ("thermal", "power", "biofilter")
                            if ln in bs
                        }
                except Exception as e:
                    # base_status synthesis is optional; survival_ticks above is
                    # already recorded and must not be lost to this failure.
                    print(
                        f"warn: terminal base_status synthesis failed: {e!r}",
                        file=sys.stderr,
                    )

        # Latch: emit the terminal reward once, then 0.0 thereafter.
        if self._terminal_reward_emitted:
            reward = 0.0
        else:
            reward = self._terminal_reward or 0.0
            self._terminal_reward_emitted = True

        # A4: report the canonical episode reward (dense shaping sum + terminal)
        # consistently for offline analysis.
        metadata["reward_attribution"] = ATTRIBUTION_TERMINAL
        metadata["terminal_reward"] = float(self._terminal_reward or 0.0)
        metadata["shaping_reward_sum"] = float(self._shaping_reward_sum)
        metadata["episode_reward"] = compute_episode_reward(
            self._shaping_reward_sum, self._terminal_reward or 0.0,
        )
        text = self._terminal_obs_text
        if self.fog_views_active() and agent_id is not None:
            text = self._terminal_text(agent_id)
        return ToolOutput(
            blocks=[TextBlock(text=text or "Episode ended.")],
            metadata=metadata,
            reward=reward,
            finished=True,
        )

    def _terminal_dispatched_output(self, agent_id, tick_before):
        """Return a terminal reply with the ticks of an action already sent."""
        output = self._make_terminal_output(agent_id)
        terminal_tick = (output.metadata or {}).get("survival_ticks")
        if type(terminal_tick) is int and terminal_tick >= tick_before:
            output.metadata.update(tick_before=tick_before, tick_after=terminal_tick)
        return output

    def _validate_agent_id(self, agent_id):
        """Raise ValueError if agent_id is out of range."""
        if agent_id < 0 or agent_id >= self._agent_count:
            raise ValueError(
                f"agent_id {agent_id} out of range [0, {self._agent_count})"
            )

    def _agent_id_error_tool_out(self, exc: ValueError) -> ToolOutput:
        """Convert an out-of-range agent_id ValueError into a tool-error
        response. Without this, the unhandled ValueError propagates
        through OR's SSE/HTTP layer, kills the OR session, and forces
        the cookbook to retry the entire rollout from turn 0 (losing
        all in-flight progress for that rollout). Returning a
        ToolOutput error lets the model see the bounds via the wrapped
        ValueError message and retry with a different agent on the
        next turn instead.
        """
        return ToolOutput(
            blocks=[TextBlock(text=f"Error: {exc}.")],
            metadata={"error": "agent_id_out_of_range"},
            reward=0.0,
            finished=False,
        )

    def _record_command(self, agent_id: int, summary: str) -> None:
        """Append a command summary to the rolling history, capped at limit.

        Tick + the agent's location at dispatch time are read from the
        latest observation, so each entry timestamps where the agent was
        when it received the command (not where it ends up later).
        """
        if self._command_history_limit <= 0:
            return
        latest = self.bridge.get_latest_observation(agent_id) if self.bridge else None
        tick = (latest or {}).get("tick", 0)
        loc_str = "?"
        loc = ((latest or {}).get("self_state") or {}).get("location") or {}
        kind = loc.get("kind")
        if kind == "in_zone":
            zid = loc.get("zone_id")
            if zid is not None:
                loc_str = f"Z{zid}"
        elif kind == "on_route":
            rid = loc.get("route_id")
            if rid is not None:
                loc_str = f"R{rid}"
        annotated = f"{summary} @ {loc_str}"
        self._command_history.append((int(tick), int(agent_id), annotated))
        overflow = len(self._command_history) - self._command_history_limit
        if overflow > 0:
            del self._command_history[:overflow]

    def _execute_action(self, agent_id, action):
        return self._execute_action_sync(agent_id, action)

    async def _execute_action_async(self, agent_id, action):
        return await asyncio.to_thread(self._execute_action_sync, agent_id, action)

    def call_tool_sync(self, action_name, params):
        method = getattr(self, action_name)
        result = method(params)
        if inspect.isawaitable(result):
            return asyncio.run(result)
        return result

    def _execute_action_sync(self, agent_id, action):
        """Send an action and wait for the outcome observation.

        Polls the observation buffer until a newer tick appears for this agent,
        rather than using a fixed sleep. This keeps rapid-fire commands fast.

        Serialized via _action_lock to prevent concurrent tool calls from
        racing on prev_all_obs and last_command_tick.
        """
        if (self._check_finished_at_barrier() if self._synchronous
                else self._check_finished()):
            return self._make_terminal_output(agent_id)

        # agent_id validation is now performed by each calling tool method
        # (move_to / gather / process / deposit / repel) BEFORE entering
        # _execute_action_async, so an out-of-range id returns a clean
        # tool-error response rather than crashing through OR's SSE layer.
        # See _agent_id_error_tool_out for the rationale.

        if self._dispatch_batch is not None:
            with self._action_lock:
                self._dispatch_batch.append((int(agent_id), action))
                index = len(self._dispatch_batch) - 1
            return ToolOutput(
                blocks=[TextBlock(text="Dispatch queued in the open batch.")],
                metadata={
                    "deferred_dispatch": True,
                    "batch_index": index,
                    "acting_agent_id": int(agent_id),
                },
                reward=0.0,
                finished=False,
            )

        with self._action_lock:
            if (self._check_finished_at_barrier() if self._synchronous
                    else self._check_finished()):
                return self._make_terminal_output(agent_id)
            prev_obs = self.bridge.get_latest_observation(agent_id)
            tick_before = prev_obs.get("tick", 0) if prev_obs else 0
            prev_tick = tick_before
            requested_action = _requested_action_name(action)
            block_until_complete = (
                self._synchronous
                and self._sync_action_mode == "blocking"
                and requested_action in _SYNC_BLOCKING_ACTION_TYPES
            )
            advanced_ticks = 0
            progress_last_emitted = 0.0

            self.bridge.send_action(agent_id, action)

            curr_obs = prev_obs
            while True:
                if self._synchronous:
                    resp = self.bridge.request_advance_ticks(1)
                    if resp.get("status") != "ok":
                        raise RuntimeError(f"advance_ticks failed: {resp}")
                    advanced_ticks += 1
                    if advanced_ticks > 5000:
                        raise RuntimeError(
                            f"synchronous action exceeded 5000 ticks without resolving: {requested_action}"
                        )
                    now = time.monotonic()
                    if block_until_complete and (advanced_ticks == 1 or now - progress_last_emitted >= 1.0):
                        _emit_progress_event({
                            "kind": "action_progress",
                            "action": requested_action,
                            "agent_id": agent_id,
                            "advanced_ticks": advanced_ticks,
                            "tick_before": tick_before,
                            "latest_tick": prev_tick,
                        })
                        progress_last_emitted = now

                if self._synchronous:
                    # Every scientist's observation of the tick, not only
                    # this one's: see ZmqBridge.wait_for_requested_tick.
                    self.bridge.wait_for_requested_tick()
                    curr_obs = self.bridge.get_latest_observation(agent_id)
                    prev_tick = max(prev_tick, int((curr_obs or {}).get("tick", 0) or 0))
                else:
                    poll_timeout = compute_poll_timeout(self._tick_rate)
                    deadline = time.monotonic() + poll_timeout
                    while time.monotonic() < deadline:
                        curr_obs = self.bridge.get_latest_observation(agent_id)
                        if curr_obs and curr_obs.get("tick", 0) > prev_tick:
                            prev_tick = curr_obs.get("tick", 0)
                            break
                        if self._check_finished():
                            return self._terminal_dispatched_output(agent_id, tick_before)
                        time.sleep(0.01)

                if (self._check_finished_at_barrier() if self._synchronous
                        else self._check_finished()):
                    return self._terminal_dispatched_output(agent_id, tick_before)

                if not block_until_complete:
                    break

                last_action = (curr_obs or {}).get("last_action_outcome") or {}
                result = last_action.get("result")
                executed = _normalize_action_name(
                    (last_action.get("action_executed") or {}).get("action_type")
                )
                # Both "started" (dispatch tick) and "pending" (continuation
                # tick) indicate the action is still in progress in
                # synchronous mode; keep polling until Success/Interrupted/
                # FailedPrecondition or the agent's action_executed changes.
                if result not in ("started", "pending") or executed != requested_action:
                    break

            all_obs = self.bridge.get_all_latest()

            if self._check_finished():
                return self._terminal_dispatched_output(agent_id, tick_before)

            if requested_action == "set_team_marker":
                return self._resolve_marker_locked(
                    agent_id, action["SetTeamMarker"]["text"], tick_before, all_obs,
                )
            if requested_action in ("claim_team_task", "release_team_task"):
                wire = "ClaimTeamTask" if requested_action == "claim_team_task" else "ReleaseTeamTask"
                return self._resolve_team_task_locked(
                    agent_id, requested_action, action[wire]["owner"],
                    action[wire]["updated_tick"],
                    action[wire].get("text"), tick_before, all_obs,
                )
            if requested_action == "publish_route":
                return self._resolve_route_report_locked(
                    agent_id, action["PublishRoute"]["route_id"], tick_before, all_obs,
                )
            return self._resolve_dispatch_locked(
                agent_id, requested_action, tick_before, block_until_complete,
                all_obs, self.prev_all_obs,
            )

    def _resolve_dispatch_locked(
        self, agent_id, requested_action, tick_before, block_until_complete,
        all_obs, prev_all_obs, deposit_events=None,
    ):
        """Post-dispatch bookkeeping and reward for one sent action.

        Called with _action_lock held, after the clock advanced past the
        dispatch tick. prev_all_obs is the observation set from before the
        dispatch (for interrupt attribution and the deposit reward); a
        batch passes the same pre-batch set for every member.

        deposit_events, when not None, replaces this member's own deposit
        credit computation: a batch computes deposit credit jointly over
        every member (see commit_dispatch_batch) and passes each member its
        share. A single dispatch leaves it None.
        """
        agent_obs = all_obs.get(agent_id, {})
        new_lao = (agent_obs.get("last_action_outcome") or {})
        new_result = new_lao.get("result")
        # Keep command bookkeeping aligned with the sim's ActionBuffer.
        # Any dispatched non-Move replaces movement even when that command
        # subsequently fails its own precondition. A Move target remains
        # active across intermediate graph hops, but not after final
        # arrival or a terminal move outcome.
        agent_ss = agent_obs.get("self_state") or {}
        if requested_action != "move":
            self._commanded_target_zones.pop(int(agent_id), None)
        elif agent_ss.get("location", {}).get("kind") == "in_zone":
            arrived_zone = agent_ss.get("location", {}).get("zone_id")
            if (
                arrived_zone is not None
                and self._commanded_target_zones.get(int(agent_id)) == arrived_zone
            ):
                self._commanded_target_zones.pop(int(agent_id), None)
        if requested_action == "move" and new_result not in ("started", "pending"):
            self._commanded_target_zones.pop(int(agent_id), None)
        # Dispatch-time reward emission (PR adding ActionResult::Started).
        # The sim now signals "first tick of multi-tick action" with
        # result=="started" (vs "pending" for continuation ticks). This
        # lets us credit gather/process exactly once per dispatch instead
        # of relying on inventory-delta detection -- the latter loses
        # process events when raw->processed->empty collapses between
        # observations at LLM cadence (~5Hz, 30-tick process).
        reward_events: list[dict] = []
        prev_agent_obs = (
            prev_all_obs.get(agent_id) if prev_all_obs else None
        )
        prev_lao = (prev_agent_obs or {}).get("last_action_outcome") or {}
        prev_result = prev_lao.get("result")
        prev_kind = _normalize_action_name(
            (prev_lao.get("action_executed") or {}).get("action_type")
        )
        # Interrupt attribution (#182). Authoritative path: the sim
        # publishes last_action_outcome.interrupted_prior exactly once, on
        # the tick an in-flight action was interrupted, even when a later
        # apply_* system overwrote the visible Interrupted result in the
        # same tick (#185). Scanning the elapsed ticks for that record
        # covers the previously masked transitions (gather->process,
        # gather->deposit/build/repair/repel) as well as everything the
        # old transient scan saw. cause=="sim" records are surfaced but
        # never penalised (environment-caused; punishing the victim), and
        # a window that carries any prior skips the fallback so the same
        # interruption can never be counted twice.
        priors = self._interrupted_priors_since(agent_id, tick_before)
        if priors:
            for prior in priors:
                if should_emit_interrupt_from_prior(prior):
                    emit_interrupt_penalty(
                        agent_id, prior.get("kind"), reward_events,
                        gather_duration=self._gather_duration,
                        process_duration=self._process_duration,
                    )
                    # A single dispatch cancels at most one in-flight
                    # action; emit at most one penalty per window.
                    break
        else:
            # FALLBACK for sims predating interrupted_prior: key off the
            # sim's deterministic Interrupted ActionResult, either on the
            # resolved observation or anywhere in the elapsed ticks. On a
            # #182-aware sim any Interrupted result co-publishes an
            # interrupted_prior, so this branch is only reached when the
            # field is genuinely absent (older sim) -- no double-count.
            interrupted_signal = (
                new_result == "interrupted"
                or self._interrupt_observed_since(agent_id, tick_before)
            )
            if should_emit_interrupt(
                prev_result, prev_kind,
                "interrupted" if interrupted_signal else new_result,
                requested_action,
            ):
                emit_interrupt_penalty(
                    agent_id, prev_kind, reward_events,
                    gather_duration=self._gather_duration,
                    process_duration=self._process_duration,
                )
        # Per-action dispatch reward / failure penalty.
        # Deposit's success path is intentionally a no-op here: deposit
        # has no entry in _DISPATCH_REWARD_BY_KIND because its value
        # depends on a per-subsystem buffer-delta fraction. We fall
        # through to emit_deposit_reward below for the deposit success
        # case. A failed deposit IS credited here (penalty path is
        # kind-agnostic).
        emit_dispatch_reward(
            requested_action, new_result, agent_id, reward_events,
        )
        # Deposit (instant) needs buffer-delta math for split credit.
        if deposit_events is not None:
            reward_events.extend(deposit_events)
        elif requested_action == "deposit" and new_result == "success":
            deposit_intents = _deposit_intents(
                agent_id, prev_agent_obs, agent_obs,
            )
            if deposit_intents:
                prev_obs_any = next(iter(prev_all_obs.values())) \
                    if prev_all_obs else {}
                curr_obs_any = next(iter(all_obs.values())) if all_obs else {}
                emit_deposit_reward(
                    deposit_intents, prev_obs_any, curr_obs_any, reward_events,
                )
        # Total reward is the sum of dispatch-time events. The legacy
        # inventory-delta path (compute_step_reward) is intentionally not
        # called here -- every productive event for the acting agent is
        # emitted at dispatch above. A teammate's pending gather/process
        # that completes-with-failure during this OR step would have been
        # emitted at the teammate's earlier dispatch (precondition
        # failures) or won't be credited at all (rare completion-time
        # failures); accepted trade-off for clean single-source attribution.
        reward = sum(e["value"] for e in reward_events)
        # A4: accumulate the dense shaping reward so the canonical episode
        # reward (shaping sum + terminal) can be reported at termination.
        self._shaping_reward_sum += reward

        view = fog_view(self, agent_id, all_obs)
        obs_text = format_observation(
            agent_id, agent_obs, view.all_obs,
            self.episode_info,
            self.last_command_tick,
            grounded=self._grounded_observation,
            commanded_targets=view.commanded_targets,
            recent_commands=list(view.recent_commands),
            reward_breakdown=reward_events if self._debug_show_reward_breakdown else None,
            )

        self.prev_all_obs = all_obs
        self.last_command_tick = agent_obs.get("tick", self.last_command_tick)
        last_action = agent_obs.get("last_action_outcome") or {}
        metadata = {
            "tick_before": tick_before,
            "tick_after": agent_obs.get("tick", tick_before),
            "action_elapsed_ticks": max(0, agent_obs.get("tick", tick_before) - tick_before),
            "action_result": last_action.get("result"),
            "action_type": _normalize_action_name(
                (last_action.get("action_executed") or {}).get("action_type")
            ),
            "blocking_synchronous_action": block_until_complete,
            "sync_action_mode": self._sync_action_mode,
            # Per-event reward breakdown -- lets trainers re-route credit
            # to the dispatching agent's last turn instead of the unrelated
            # tool call that happened to observe the completion. See
            # openreward/reward.py compute_step_reward and
            # tools/tinker/main.py complete_rollout.
            "acting_agent_id": int(agent_id),
            "reward_breakdown": reward_events,
        }
        if self.fauna is not None:
            metadata.update(repel_step_metadata(agent_obs))
        if self.corruption is not None:
            metadata.update(quarantine_step_metadata(agent_obs))

        return ToolOutput(
            blocks=[TextBlock(text=obs_text)],
            metadata=metadata,
            reward=reward,
            finished=False,
        )

    # -- Batched dispatch (per-agent controllers) --

    def begin_dispatch_batch(self) -> None:
        """Open a dispatch batch.

        Until commit_dispatch_batch, every action tool (move_to, gather,
        process, deposit, repel) validates and records its command as usual
        but queues it instead of sending it and stepping the clock; the tool
        returns a placeholder whose metadata carries deferred_dispatch=True.
        A tool that rejects its call before dispatch (an invalid move target,
        a gather with no matching node) returns its rejection as before and
        queues nothing. Requires the paused non-blocking clock, where one
        dispatch otherwise advances exactly one tick.
        """
        if not self._synchronous or self._sync_action_mode != "nonblocking":
            raise RuntimeError(
                "dispatch batches require synchronous=True and "
                "sync_action_mode='nonblocking'"
            )
        if self._dispatch_batch is not None:
            raise RuntimeError("a dispatch batch is already open")
        self._dispatch_batch = []

    def commit_dispatch_batch(self) -> list[ToolOutput]:
        """Send every queued command in queue order, advance one tick, and
        return one resolved ToolOutput per command (queue order).

        All commands are sent against the same tick and take effect on the
        single advanced tick. Each result is resolved exactly as a single
        dispatch would be (bookkeeping, dispatch reward, metadata), with the
        pre-batch observation set as the reference for every member. An empty
        batch sends nothing and does not advance.
        """
        batch = self._dispatch_batch
        self._dispatch_batch = None
        if not batch:
            return []
        if self._check_finished_at_barrier():
            return [self._make_terminal_output(agent_id) for agent_id, _ in batch]
        with self._action_lock:
            if self._check_finished_at_barrier():
                return [self._make_terminal_output(agent_id) for agent_id, _ in batch]
            prev_all_obs = self.prev_all_obs
            sent = []
            for agent_id, action in batch:
                prev_obs = self.bridge.get_latest_observation(agent_id)
                tick_before = prev_obs.get("tick", 0) if prev_obs else 0
                if isinstance(action, _MessageSend):
                    # A send is a side channel: its messages go to the
                    # sender's outbox and leave its action slot alone.
                    sent.append((agent_id, action, tick_before))
                    for wire in action.plan.actions:
                        self.bridge.send_action(agent_id, wire)
                    continue
                sent.append((agent_id, _requested_action_name(action), tick_before))
                self.bridge.send_action(agent_id, action)
            resp = self.bridge.request_advance_ticks(1)
            if resp.get("status") != "ok":
                raise RuntimeError(f"advance_ticks failed: {resp}")
            self.bridge.wait_for_requested_tick()
            # The terminal score and the last observation travel on different
            # sockets. The observation can arrive first, so resolve the score
            # on the control socket before choosing an action or terminal reply.
            if self._check_finished_at_barrier():
                return [self._terminal_dispatched_output(agent_id, tick_before)
                        for agent_id, _, tick_before in sent]
            all_obs = self.bridge.get_all_latest()
            actions_only = [
                entry for entry in sent
                if not isinstance(entry[1], _MessageSend)
                and entry[1] not in ("set_team_marker", "claim_team_task", "release_team_task",
                                     "publish_route")
            ]
            deposit_events = _batch_deposit_events(actions_only, prev_all_obs, all_obs)
            outputs = []
            for (agent_id, requested, tick_before), (_, action) in zip(sent, batch):
                if isinstance(requested, _MessageSend):
                    outputs.append(self._resolve_message_locked(
                        agent_id, requested, tick_before, all_obs,
                    ))
                    continue
                if requested == "set_team_marker":
                    outputs.append(self._resolve_marker_locked(
                        agent_id, action["SetTeamMarker"]["text"],
                        tick_before, all_obs,
                    ))
                    continue
                if requested in ("claim_team_task", "release_team_task"):
                    wire = "ClaimTeamTask" if requested == "claim_team_task" else "ReleaseTeamTask"
                    outputs.append(self._resolve_team_task_locked(
                        agent_id, requested, action[wire]["owner"],
                        action[wire]["updated_tick"],
                        action[wire].get("text"), tick_before, all_obs,
                    ))
                    continue
                if requested == "publish_route":
                    outputs.append(self._resolve_route_report_locked(
                        agent_id, action["PublishRoute"]["route_id"],
                        tick_before, all_obs,
                    ))
                    continue
                output = self._resolve_dispatch_locked(
                    agent_id, requested, tick_before, False, all_obs, prev_all_obs,
                    deposit_events=deposit_events.get(agent_id, []),
                )
                _tag_gather_node(output, _gather_node_of(action))
                outputs.append(output)
            return outputs

    def _resolve_marker_locked(self, agent_id, text, tick_before, all_obs):
        """Resolve a side action from this seat's board without interrupt credit."""
        agent_obs = all_obs.get(agent_id, all_obs.get(str(agent_id), {})) or {}
        marker = next(
            (row for row in agent_obs.get("team_markers") or []
             if row.get("owner") == agent_id),
            None,
        )
        accepted = bool(
            marker and marker.get("text") == text
            and int(marker.get("updated_tick", -1)) > tick_before
        )
        outcome = agent_obs.get("last_action_outcome") or {}
        result = "success" if accepted else "unconfirmed"
        detail = None
        if not accepted and _normalize_action_name(
            (outcome.get("action_submitted") or {}).get("action_type")
        ) == "set_team_marker":
            result = outcome.get("result") or "unconfirmed"
            detail = outcome.get("detail")
        view = fog_view(self, agent_id, all_obs)
        obs_text = format_observation(
            agent_id, agent_obs, view.all_obs, self.episode_info,
            self.last_command_tick, grounded=self._grounded_observation,
            commanded_targets=view.commanded_targets,
            recent_commands=list(view.recent_commands),
        )
        self.prev_all_obs = all_obs
        return ToolOutput(
            blocks=[TextBlock(text=f"Team marker {result}.\n\n{obs_text}")],
            metadata={
                "tick_before": tick_before,
                "tick_after": agent_obs.get("tick", tick_before),
                "action_result": result,
                "action_type": "set_team_marker",
                "acting_agent_id": int(agent_id),
                "detail": detail,
                "reward_breakdown": [],
            },
            reward=0.0,
            finished=False,
        )

    def _resolve_route_report_locked(self, agent_id, route_id, tick_before, all_obs):
        """Resolve a route report from this seat's board without interrupt credit."""
        agent_obs = all_obs.get(agent_id, all_obs.get(str(agent_id), {})) or {}
        report = next(
            (row for row in agent_obs.get("shared_routes") or []
             if (row.get("route") or {}).get("route_id") == route_id
             and row.get("owner") == agent_id),
            None,
        )
        accepted = bool(report and int(report.get("updated_tick", -1)) > tick_before)
        outcome = agent_obs.get("last_action_outcome") or {}
        result = "success" if accepted else "unconfirmed"
        detail = None
        if not accepted and _normalize_action_name(
            (outcome.get("action_submitted") or {}).get("action_type")
        ) == "publish_route":
            result = outcome.get("result") or "unconfirmed"
            detail = outcome.get("detail")
        view = fog_view(self, agent_id, all_obs)
        obs_text = format_observation(
            agent_id, agent_obs, view.all_obs, self.episode_info,
            self.last_command_tick, grounded=self._grounded_observation,
            commanded_targets=view.commanded_targets,
            recent_commands=list(view.recent_commands),
        )
        self.prev_all_obs = all_obs
        return ToolOutput(
            blocks=[TextBlock(text=f"Route report {result}.\n\n{obs_text}")],
            metadata={
                "tick_before": tick_before,
                "tick_after": agent_obs.get("tick", tick_before),
                "action_result": result,
                "action_type": "publish_route",
                "acting_agent_id": int(agent_id),
                "detail": detail,
                "reward_breakdown": [],
            },
            reward=0.0,
            finished=False,
        )

    def _resolve_team_task_locked(
        self, agent_id, action_type, owner, updated_tick, text, tick_before, all_obs,
    ):
        """Resolve a board side action without changing work attribution."""
        agent_obs = all_obs.get(agent_id, all_obs.get(str(agent_id), {})) or {}
        marker = next((row for row in agent_obs.get("team_markers") or []
                       if row.get("owner") == owner), None)
        accepted = bool(
            marker and marker.get("updated_tick") == updated_tick
            and (action_type != "claim_team_task" or marker.get("text") == text)
            and (marker.get("claimed_by") == agent_id if action_type == "claim_team_task"
                 else marker.get("claimed_by") is None)
        )
        outcome = agent_obs.get("last_action_outcome") or {}
        submitted = _normalize_action_name(
            (outcome.get("action_submitted") or {}).get("action_type"))
        if accepted:
            result = "success"
        elif submitted == action_type:
            result = outcome.get("result") or "unconfirmed"
        else:
            result = "unconfirmed"
        view = fog_view(self, agent_id, all_obs)
        obs_text = format_observation(
            agent_id, agent_obs, view.all_obs, self.episode_info,
            self.last_command_tick, grounded=self._grounded_observation,
            commanded_targets=view.commanded_targets,
            recent_commands=list(view.recent_commands),
        )
        self.prev_all_obs = all_obs
        return ToolOutput(
            blocks=[TextBlock(text=f"Team task {result}.\n\n{obs_text}")],
            metadata={
                "tick_before": tick_before,
                "tick_after": agent_obs.get("tick", tick_before),
                "action_result": result,
                "action_type": action_type,
                "acting_agent_id": int(agent_id),
                "detail": outcome.get("detail") if not accepted and submitted == action_type else None,
                "reward_breakdown": [],
            },
            reward=0.0,
            finished=False,
        )

    def _resolve_message_locked(self, agent_id, send, tick_before, all_obs):
        """The result of one send_message after its batch advanced: the
        sender's receipts for these messages, read from its observation of
        the send tick (the sim writes them there, in send order). A send is
        not the sender's action, so nothing here touches the commanded
        target, the dispatch reward or the interrupt bookkeeping."""
        agent_obs = all_obs.get(agent_id, all_obs.get(str(agent_id), {})) or {}
        count = len(send.plan.actions)
        receipts = list(agent_obs.get("message_receipts") or [])[-count:]
        statuses = [r.get("status") for r in receipts]
        if not receipts:
            result = "no_receipt"
        elif all(s == statuses[0] for s in statuses):
            result = statuses[0]
        else:
            result = "mixed"
        remaining = (
            ((agent_obs.get("available_actions") or {}).get("can_send_message") or {})
            .get("bandwidth_remaining")
        )
        view = fog_view(self, agent_id, all_obs)
        obs_text = format_observation(
            agent_id, agent_obs, view.all_obs,
            self.episode_info,
            self.last_command_tick,
            grounded=self._grounded_observation,
            commanded_targets=view.commanded_targets,
            recent_commands=list(view.recent_commands),
        )
        header = (
            f"Message sent: agent {agent_id} {send.plan.summary}: {result}, "
            f"charged {sum(int(r.get('cost', 0) or 0) for r in receipts)}, "
            f"{remaining} units left."
        )
        self.prev_all_obs = all_obs
        return ToolOutput(
            blocks=[TextBlock(text=header + "\n\n" + obs_text)],
            metadata={
                "tick_before": tick_before,
                "tick_after": agent_obs.get("tick", tick_before),
                "action_elapsed_ticks": max(
                    0, int(agent_obs.get("tick", tick_before)) - int(tick_before)
                ),
                "action_result": result,
                "action_type": "send_message",
                "acting_agent_id": int(agent_id),
                "message_receipts": receipts,
                "message_kinds": list(send.plan.kinds),
                "message_cost_planned": int(send.plan.cost),
                "bandwidth_remaining": remaining,
                "reward_breakdown": [],
            },
            reward=0.0,
            finished=False,
        )

    def abort_dispatch_batch(self) -> int:
        """Drop an open batch without sending it; return the dropped count."""
        batch = self._dispatch_batch
        self._dispatch_batch = None
        return len(batch or [])

    def clock_observation(
        self, agent_id: int, tick_before: int, *, clock_control: str,
        wait_status: str | None = None,
    ) -> ToolOutput:
        """The advance_ticks / wait_for result shape for time a runner moved
        itself: agent_id's observation now, with tick_before and the ticks
        advanced since it. The per-agent runner uses it to answer a
        scientist's clock call on the tick that scientist wakes."""
        with self._action_lock:
            if self._check_finished():
                return self._make_terminal_output(agent_id)
            current = self.bridge.get_latest_observation(agent_id) or {}
            advanced = max(0, int(current.get("tick", tick_before)) - int(tick_before))
            return self._clock_observation_output(
                agent_id,
                int(tick_before),
                advanced,
                clock_control=clock_control,
                wait_status=wait_status,
            )

    def _clock_tool_error(self, message: str) -> ToolOutput:
        return ToolOutput(
            blocks=[TextBlock(text=f"Error: {message}")],
            metadata={
                "error": "clock_control_unavailable",
                "sync_action_mode": self._sync_action_mode,
            },
            reward=0.0,
            finished=False,
        )

    def _require_manual_clock(self) -> ToolOutput | None:
        if not self._synchronous:
            return self._clock_tool_error(
                "clock controls require synchronous=True"
            )
        if self._sync_action_mode != "nonblocking":
            return self._clock_tool_error(
                "clock controls require sync_action_mode='nonblocking'"
            )
        return None

    def _request_clock_advance_locked(self, count: int, agent_id: int) -> int:
        """Advance a paused sim and wait for the selected observation buffer."""
        previous = self.bridge.get_latest_observation(agent_id) or {}
        tick_before = int(previous.get("tick", 0))
        response = self.bridge.request_advance_ticks(count)
        if response.get("status") != "ok":
            raise RuntimeError(f"advance_ticks failed: {response}")

        # Every scientist's observation of the last tick (or the episode's
        # end), with no short wall-clock cutoff: see
        # ZmqBridge.wait_for_requested_tick. It raises rather than return on
        # a stale view.
        self.bridge.wait_for_requested_tick()
        current = self.bridge.get_latest_observation(agent_id) or {}
        current_tick = int(current.get("tick", tick_before))
        return max(0, current_tick - tick_before)

    def _clock_observation_output(
        self,
        agent_id: int,
        tick_before: int,
        advanced_ticks: int,
        *,
        clock_control: str,
        wait_status: str | None = None,
    ) -> ToolOutput:
        if self._check_finished_at_barrier():
            terminal = self._make_terminal_output(agent_id)
            metadata = dict(terminal.metadata or {})
            scored_tick = metadata.get("survival_ticks")
            if type(scored_tick) is int and scored_tick >= tick_before:
                advanced_ticks = scored_tick - tick_before
            metadata.update({
                "tick_before": tick_before,
                "tick_after": tick_before + advanced_ticks,
                "advanced_ticks": advanced_ticks,
                "clock_control": clock_control,
                "sync_action_mode": self._sync_action_mode,
            })
            if wait_status is not None:
                metadata["wait_status"] = wait_status
            terminal.metadata = metadata
            return terminal

        all_obs = self.bridge.get_all_latest()
        agent_obs = all_obs.get(agent_id, {})
        tick_after = int(agent_obs.get("tick", tick_before + advanced_ticks))
        view = fog_view(self, agent_id, all_obs)
        obs_text = format_observation(
            agent_id,
            agent_obs,
            view.all_obs,
            self.episode_info,
            self.last_command_tick,
            grounded=self._grounded_observation,
            commanded_targets=view.commanded_targets,
            recent_commands=list(view.recent_commands),
        )
        self.prev_all_obs = all_obs
        self.last_command_tick = tick_after
        last_action = agent_obs.get("last_action_outcome") or {}
        metadata = {
            "tick_before": tick_before,
            "tick_after": tick_after,
            "advanced_ticks": max(0, tick_after - tick_before),
            "clock_control": clock_control,
            "sync_action_mode": self._sync_action_mode,
            "action_result": last_action.get("result"),
            "action_type": _normalize_action_name(
                (last_action.get("action_executed") or {}).get("action_type")
            ),
            "acting_agent_id": int(agent_id),
        }
        if wait_status is not None:
            metadata["wait_status"] = wait_status
        if self.fauna is not None:
            metadata.update(repel_step_metadata(agent_obs))
        if self.corruption is not None:
            metadata.update(quarantine_step_metadata(agent_obs))
        return ToolOutput(
            blocks=[TextBlock(text=obs_text)],
            metadata=metadata,
            reward=0.0,
            finished=False,
        )

    # -- Tools --

    @tool
    def observe(self, params: ObserveParams) -> ToolOutput:
        """Observe an agent's current state without sending an action or directly advancing the sim. It does not interrupt in-flight work. Realtime or latency-replay clocks may still advance around the call."""
        with self._action_lock:
            if self._check_finished():
                return self._make_terminal_output(params.agent_id)

        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)

        all_obs = self.bridge.get_all_latest()
        agent_obs = all_obs.get(params.agent_id, {})
        view = fog_view(self, params.agent_id, all_obs)

        obs_text = format_observation(
            params.agent_id, agent_obs, view.all_obs,
            self.episode_info,
            self.last_command_tick,
            grounded=self._grounded_observation,
            commanded_targets=view.commanded_targets,
            recent_commands=list(view.recent_commands),
        )

        # Observation-only: no reward delta, just return current state
        return ToolOutput(
            blocks=[TextBlock(text=obs_text)],
            reward=0.0,
            finished=False,
        )

    @tool
    def advance_ticks(self, params: AdvanceTicksParams) -> ToolOutput:
        """Advance a paused non-blocking simulation by an explicit tick count."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        unavailable = self._require_manual_clock()
        if unavailable is not None:
            return unavailable
        with self._action_lock:
            if self._check_finished_at_barrier():
                return self._make_terminal_output(params.agent_id)
            previous = self.bridge.get_latest_observation(params.agent_id) or {}
            tick_before = int(previous.get("tick", 0))
            advanced = self._request_clock_advance_locked(
                params.ticks, params.agent_id
            )
            return self._clock_observation_output(
                params.agent_id,
                tick_before,
                advanced,
                clock_control="advance_ticks",
            )

    @tool
    def wait_for(self, params: WaitForParams) -> ToolOutput:
        """Advance until the selected agent's current action resolves."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        unavailable = self._require_manual_clock()
        if unavailable is not None:
            return unavailable
        with self._action_lock:
            if self._check_finished_at_barrier():
                return self._make_terminal_output(params.agent_id)
            previous = self.bridge.get_latest_observation(params.agent_id) or {}
            tick_before = int(previous.get("tick", 0))
            entry_outcome = previous.get("last_action_outcome") or {}
            entry_result = entry_outcome.get("result")
            entry_action = _normalize_action_name(
                (entry_outcome.get("action_executed") or {}).get("action_type")
            )
            if entry_result not in ("started", "pending") or not entry_action:
                return self._clock_observation_output(
                    params.agent_id,
                    tick_before,
                    0,
                    clock_control="wait_for",
                    wait_status="not_in_flight",
                )

            advanced = 0
            wait_status = "max_ticks_reached"
            for _ in range(params.max_ticks):
                advanced += self._request_clock_advance_locked(1, params.agent_id)
                if self._check_finished_at_barrier():
                    wait_status = "episode_finished"
                    break
                current = self.bridge.get_latest_observation(params.agent_id) or {}
                outcome = current.get("last_action_outcome") or {}
                result = outcome.get("result")
                action = _normalize_action_name(
                    (outcome.get("action_executed") or {}).get("action_type")
                )
                if result not in ("started", "pending") or action != entry_action:
                    wait_status = "resolved"
                    break
            return self._clock_observation_output(
                params.agent_id,
                tick_before,
                advanced,
                clock_control="wait_for",
                wait_status=wait_status,
            )

    @tool
    async def move_to(self, params: MoveParams) -> ToolOutput:
        """Command an agent to move across the zone graph.

        Provide either target_zone (preferred -- the sim auto-pathfinds across
        the graph one route at a time until the agent arrives) or target_route
        (travels along that specific route to its other endpoint from the
        agent's current zone). Once issued, the agent continues moving every
        tick until the destination is reached -- you do NOT need to reissue
        Move. A route edge is committed once entered: a new Move while ON a
        route changes the final destination, but the agent finishes the current
        edge and reroutes at the next endpoint rather than reversing mid-edge.
        """
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        try:
            if params.target_zone is not None:
                target_x, target_y = _zone_center(self.episode_info, params.target_zone)
                final_target_zone = params.target_zone
            else:
                latest = self.bridge.get_latest_observation(params.agent_id) or {}
                ss = latest.get("self_state") or {}
                current_zone = ss.get("current_zone")
                other = _route_other_endpoint(self.episode_info, params.target_route, current_zone)
                target_x, target_y = _zone_center(self.episode_info, other)
                final_target_zone = other
        except ValueError as exc:
            # Record the attempted command so the RECENT COMMANDS history
            # captures what the model tried even when the target was invalid;
            # symmetric with gather()'s no_match recording.
            if params.target_zone is not None:
                self._record_command(
                    params.agent_id,
                    f"move_to(target_zone={params.target_zone}) -> invalid",
                )
            else:
                self._record_command(
                    params.agent_id,
                    f"move_to(target_route={params.target_route}) -> invalid",
                )
            detail = f"Invalid move target: {exc}"
            return ToolOutput(
                blocks=[TextBlock(text=detail)],
                metadata={
                    "action_result": "failed_precondition",
                    "action_type": "move_to",
                    "acting_agent_id": int(params.agent_id),
                    "detail": detail,
                },
                reward=-0.01,
                finished=False,
            )

        # Header advertising the resolved destination. ETA is left to the
        # model: Euclidean-over-move_speed underestimates multi-hop graph
        # paths by 2-3x and the model sees the route lengths in the prompt.
        if params.target_route is not None:
            header = (
                f"Move dispatched: agent {params.agent_id} along R{params.target_route} "
                f"-> Z{final_target_zone}."
            )
        else:
            header = (
                f"Move dispatched: agent {params.agent_id} -> Z{final_target_zone} "
                f"(auto-pathfinding across the graph)."
            )

        # Track the active final destination so observations can distinguish it
        # from the committed current-edge heading.
        # Stale entries are reconciled after dispatch and whenever observation
        # consumers request the active-target map.
        self._commanded_target_zones[int(params.agent_id)] = int(final_target_zone)
        if params.target_route is not None:
            self._record_command(
                params.agent_id,
                f"move_to(target_route={params.target_route} -> Z{final_target_zone})",
            )
        else:
            self._record_command(
                params.agent_id,
                f"move_to(target_zone={final_target_zone})",
            )

        result = await self._execute_action_async(params.agent_id, {
            "Move": {"target": {"x": target_x, "y": target_y}}
        })
        # Prepend the header so the model sees the resolved target before the
        # full observation block.
        if result.blocks:
            existing = result.blocks[0].text or ""
            result.blocks[0] = TextBlock(text=header + "\n\n" + existing)
        return result

    @tool
    async def gather(self, params: GatherParams) -> ToolOutput:
        """Command an agent to gather from a resource node.

        Provide either resource_node (the integer node_id from the
        available_actions block) or resource_type (one of GeothermalOre,
        CryoCrystal, XenofloraSample). Resource_type resolves against nodes
        in the agent's current zone. Takes the configured gather duration
        (see the Action scale line in the prompt). The agent must be IN
        the resource node's zone (Location: IN ZONE Z<k>); on-route agents
        get FailedPrecondition.
        """
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        resolved_node = params.resource_node
        chosen_label = None
        if resolved_node is None:
            resource_type = (params.resource_type or "").strip()
            latest = self.bridge.get_latest_observation(params.agent_id) or {}
            available = (latest.get("available_actions") or {}).get("can_gather") or []
            matches = [
                g for g in available
                if str(g.get("resource_type", "")).lower() == resource_type.lower()
            ]
            if not matches:
                self._record_command(
                    params.agent_id,
                    f"gather({resource_type}) -> no_match",
                )
                detail = (
                    f"No {resource_type} node available to agent "
                    f"{params.agent_id} from its current zone. Move "
                    f"into a zone with that resource type first, "
                    f"or specify resource_node directly."
                )
                # No sim command is sent. The metadata names the rejection so
                # a consumer that replaces the text with a fresh observation
                # (the LLM harness) still surfaces it as a failed_precondition
                # instead of logging the turn as ok (harness_fixes_2026_09_10).
                return ToolOutput(
                    blocks=[TextBlock(text=detail)],
                    metadata={
                        "action_result": "failed_precondition",
                        "action_type": "gather",
                        "acting_agent_id": int(params.agent_id),
                        "detail": detail,
                    },
                    reward=-0.01,
                    finished=False,
                )
            matches.sort(key=lambda g: g.get("node_id", 0))
            resolved_node = matches[0].get("node_id")
            chosen_label = (
                f"node_{resolved_node} ({resource_type}, picked from "
                f"{len(matches)} candidate{'s' if len(matches) != 1 else ''})"
            )
            self._record_command(
                params.agent_id,
                f"gather({resource_type} -> node_{resolved_node})",
            )
        else:
            self._record_command(
                params.agent_id,
                f"gather(node_{resolved_node})",
            )

        result = await self._execute_action_async(params.agent_id, {
            "Gather": {"resource_node": resolved_node}
        })
        _tag_gather_node(result, resolved_node)
        if chosen_label and result.blocks:
            existing = result.blocks[0].text or ""
            header = f"Gather dispatched: agent {params.agent_id} on {chosen_label}."
            result.blocks[0] = TextBlock(text=header + "\n\n" + existing)
        return result

    @tool
    async def process(self, params: ProcessParams) -> ToolOutput:
        """Process a raw resource at a station. Omit recipe_id for the default conversion; use a listed can_process.recipes ID for an available alternate. Processing takes the configured duration, doubled when power is offline. In continuous mode this may return pending; in synchronous mode it blocks until the action resolves."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        label = f"process(slot={params.input_slot}, station={params.station}"
        if params.recipe_id is not None:
            label += f", recipe={params.recipe_id}"
        self._record_command(params.agent_id, label + ")")
        command = {
            "input_slot": params.input_slot,
            "station": params.station,
            "building_material": params.building_material,
        }
        if params.recipe_id is not None:
            command["recipe_id"] = params.recipe_id
        return await self._execute_action_async(params.agent_id, {"Process": command})

    @tool
    async def deposit(self, params: DepositParams) -> ToolOutput:
        """Deposit one processed inventory slot into the outpost. Instant action. Each good unit refills one point of its corresponding subsystem buffer, capped at buffer_max."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        self._record_command(
            params.agent_id,
            f"deposit(target={params.target}, slot={params.slot})",
        )
        return await self._execute_action_async(params.agent_id, {
            "Deposit": {"target": params.target, "slot": params.slot}
        })

    @tool
    async def interact(self, params: InteractParams) -> ToolOutput:
        """Use a visible one-use episode control from this scientist's current offer."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        latest = self.bridge.get_latest_observation(params.agent_id) or {}
        offers = (latest.get("available_actions") or {}).get("can_interact") or []
        offered = next((row for row in offers
                        if row.get("interaction_id") == params.interaction_id), None)
        if offered is None or not offered.get("available", False):
            if offered is None:
                detail = (
                    f"Interaction {params.interaction_id} is not currently offered "
                    f"to agent {params.agent_id}. Use an ID from its current "
                    "available_actions.can_interact list."
                )
                label = f"interact(control_{params.interaction_id}) -> not_offered"
            else:
                reason = offered.get("unavailable_reason") or "currently unavailable"
                detail = f"Interaction {params.interaction_id} is unavailable: {reason}."
                label = f"interact(control_{params.interaction_id}) -> unavailable"
            self._record_command(params.agent_id, label)
            return ToolOutput(
                blocks=[TextBlock(text=detail)],
                metadata={
                    "action_result": "failed_precondition",
                    "action_type": "interact",
                    "acting_agent_id": int(params.agent_id),
                    "detail": detail,
                },
                reward=-0.01,
                finished=False,
            )
        self._record_command(
            params.agent_id,
            f"interact(control_{params.interaction_id})",
        )
        return await self._execute_action_async(params.agent_id, {
            "Interact": {"interaction_id": params.interaction_id}
        })

    async def _infrastructure_action(self, agent_id, kind, command, offered):
        try:
            self._validate_agent_id(agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        latest = self.bridge.get_latest_observation(agent_id) or {}
        if not offered(latest.get("available_actions") or {}):
            return ToolOutput(
                blocks=[TextBlock(text=f"{kind} is not currently offered to this scientist.")],
                metadata={"action_result": "failed_precondition", "action_type": kind.lower(),
                          "acting_agent_id": agent_id},
                reward=-0.01, finished=False,
            )
        self._record_command(agent_id, f"{kind.lower()}({command})")
        return await self._execute_action_async(agent_id, {kind: command})

    @tool
    async def build(self, params: BuildParams) -> ToolOutput:
        """Build an affordable unlocked structure. Placement may still be rejected by the sim."""
        return await self._infrastructure_action(
            params.agent_id, "Build",
            {"structure_type": params.structure_type, "position": {"x": params.x, "y": params.y}},
            lambda aa: any(row["structure_type"] == params.structure_type
                           and row["can_afford"] and row.get("unlocked", True)
                           for row in (aa.get("can_build") or {}).get("buildable", [])),
        )

    @tool
    async def repair(self, params: RepairParams) -> ToolOutput:
        """Repair a structure in the scientist's current can_repair list."""
        return await self._infrastructure_action(
            params.agent_id, "Repair", {"target": params.target},
            lambda aa: any(row["structure_id"] == params.target for row in aa.get("can_repair", [])),
        )

    @tool
    async def maintain(self, params: MaintainParams) -> ToolOutput:
        """Maintain a subsystem in the scientist's current can_maintain list."""
        return await self._infrastructure_action(
            params.agent_id, "Maintenance", {"subsystem": params.subsystem.capitalize()},
            lambda aa: params.subsystem.casefold() in
            {str(value).casefold() for value in aa.get("can_maintain", [])},
        )

    @tool
    async def store_raw(self, params: StoreRawParams) -> ToolOutput:
        """Move one raw inventory stack to the shared outpost cache. Available only when this episode enables the cache."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        self._record_command(params.agent_id, f"store_raw(slot={params.slot})")
        return await self._execute_action_async(params.agent_id, {
            "StoreRaw": {"slot": params.slot}
        })

    @tool
    async def take_raw(self, params: TakeRawParams) -> ToolOutput:
        """Take one raw stack from the shared outpost cache into the first empty inventory slot."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        self._record_command(params.agent_id, f"take_raw(cache_slot={params.cache_slot})")
        return await self._execute_action_async(params.agent_id, {
            "TakeRaw": {"cache_slot": params.cache_slot}
        })

    @tool
    async def give_raw(self, params: GiveRawParams) -> ToolOutput:
        """Hand one raw inventory stack to a nearby teammate with an empty slot. Available only when this episode enables direct raw handoff."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        latest = self.bridge.get_latest_observation(params.agent_id) or {}
        offers = (latest.get("available_actions") or {}).get("can_give_raw") or []
        if not any(row.get("agent_id") == params.target
                   and params.slot in (row.get("raw_inventory_slots") or [])
                   for row in offers):
            detail = "raw handoff unavailable in this episode or for this teammate and slot"
            return ToolOutput(
                blocks=[TextBlock(text=f"Raw stack not given: {detail}.")],
                metadata={
                    "action_result": "rejected",
                    "action_type": "give_raw",
                    "acting_agent_id": int(params.agent_id),
                    "detail": detail,
                },
                reward=0.0,
                finished=False,
            )
        self._record_command(
            params.agent_id, f"give_raw(target={params.target}, slot={params.slot})")
        return await self._execute_action_async(params.agent_id, {
            "GiveRaw": {"target": params.target, "slot": params.slot}
        })

    @tool
    async def publish_route(self, params: PublishRouteParams) -> ToolOutput:
        """Publish one route you can see now to the shared route board. The
        opt-in board reaches every teammate and each report expires after its
        configured TTL. This side action does not interrupt movement or work."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        latest = self.bridge.get_latest_observation(params.agent_id) or {}
        offered = (latest.get("available_actions") or {}).get("can_publish_route") or []
        if params.route_id not in offered:
            detail = "route report unavailable in this episode or for this route"
            return ToolOutput(
                blocks=[TextBlock(text=f"Route report not published: {detail}.")],
                metadata={
                    "action_result": "rejected",
                    "action_type": "publish_route",
                    "acting_agent_id": int(params.agent_id),
                    "detail": detail,
                },
                reward=0.0,
                finished=False,
            )
        self._record_command(params.agent_id, f"publish_route(route={params.route_id})")
        return await self._execute_action_async(params.agent_id, {
            "PublishRoute": {"route_id": int(params.route_id)}
        })

    @tool
    async def repel(self, params: RepelParams) -> ToolOutput:
        """Command an agent to contribute to repelling a leviathan in a zone. In continuous mode this may return pending; in synchronous mode it blocks until the action resolves. Requires 3 agents contributing within a time window to succeed."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        self._record_command(
            params.agent_id,
            f"repel(zone={params.zone})",
        )
        return await self._execute_action_async(params.agent_id, {
            "Repel": {"zone": params.zone}
        })

    async def quarantine(self, params: QuarantineParams) -> ToolOutput:
        """File a quarantine on a scientist (P4, docs/reboot/p4_design.md
        section 5.3; not an OpenReward tool, and offered by the runner only
        on a config with a corruption schedule). The result is the filer's
        own outcome and the public events; never whether the target was
        corrupted (section 7.6)."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        if getattr(self, "corruption", None) is None:
            detail = "quarantine is not part of this episode"
            return ToolOutput(
                blocks=[TextBlock(text=f"Quarantine not filed: {detail}.")],
                metadata={
                    "action_result": "rejected",
                    "action_type": "quarantine",
                    "acting_agent_id": int(params.agent_id),
                    "detail": detail,
                },
                reward=0.0,
                finished=False,
            )
        self._record_command(params.agent_id, f"quarantine(target={params.target})")
        return await self._execute_action_async(params.agent_id, {
            "Quarantine": {"target": int(params.target)}
        })

    @tool
    async def set_team_marker(self, params: SetTeamMarkerParams) -> ToolOutput:
        """Place or update one shared note from your current zone. The opt-in
        board reaches every teammate and expires after its configured TTL.
        This side action does not interrupt movement or work."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        latest = self.bridge.get_latest_observation(params.agent_id) or {}
        info = (latest.get("available_actions") or {}).get("can_set_team_marker")
        if not info:
            detail = "team marker unavailable in this episode or location"
        elif not params.text.strip() or len(params.text.encode("utf-8")) > 64:
            detail = "team marker text needs 1 to 64 UTF-8 bytes"
        else:
            detail = None
        if detail is not None:
            return ToolOutput(
                blocks=[TextBlock(text=f"Team marker not set: {detail}.")],
                metadata={
                    "action_result": "rejected",
                    "action_type": "set_team_marker",
                    "acting_agent_id": int(params.agent_id),
                    "detail": detail,
                },
                reward=0.0,
                finished=False,
            )
        self._record_command(params.agent_id, "set_team_marker")
        return await self._execute_action_async(params.agent_id, {
            "SetTeamMarker": {"text": params.text}
        })

    async def _team_task(self, params: TeamTaskParams, *, claim: bool) -> ToolOutput:
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        latest = self.bridge.get_latest_observation(params.agent_id) or {}
        row = next((row for row in latest.get("team_markers") or []
                    if row.get("owner") == params.owner), None)
        action_type = "claim_team_task" if claim else "release_team_task"
        if row is None:
            detail = "team task is unavailable or expired"
        elif row.get("updated_tick") != params.updated_tick:
            detail = "team task changed since it was observed"
        elif claim and row.get("text") != params.text:
            detail = "team task changed since it was observed"
        elif claim and row.get("claimed_by") is not None:
            detail = "team task is already claimed"
        elif not claim and row.get("claimed_by") != params.agent_id:
            detail = "only the claiming scientist can release this team task"
        else:
            detail = None
        if detail is not None:
            return ToolOutput(
                blocks=[TextBlock(text=f"Team task unchanged: {detail}.")],
                metadata={"action_result": "rejected", "action_type": action_type,
                          "acting_agent_id": int(params.agent_id), "detail": detail},
                reward=0.0, finished=False,
            )
        self._record_command(params.agent_id, f"{action_type}(owner={params.owner})")
        action = "ClaimTeamTask" if claim else "ReleaseTeamTask"
        payload = {"owner": int(params.owner), "updated_tick": int(params.updated_tick)}
        if claim:
            payload["text"] = params.text
        return await self._execute_action_async(params.agent_id, {
            action: payload
        })

    @tool
    async def claim_team_task(self, params: TeamTaskParams) -> ToolOutput:
        """Claim an unclaimed note on the opt-in team task board."""
        return await self._team_task(params, claim=True)

    @tool
    async def release_team_task(self, params: TeamTaskParams) -> ToolOutput:
        """Release this scientist's claim on a team task."""
        return await self._team_task(params, claim=False)

    def send_message(self, params: SendMessageParams) -> ToolOutput:
        """Send a sighting, claim or note on the side channel (the per-agent
        messaging arm; not an OpenReward tool).

        The call is validated first (plan_message) against the sender's
        latest observation: a failed validation sends nothing and returns
        the reason with action_result "rejected". Inside an open dispatch
        batch the messages are queued and go out with the batch; the result
        then resolves from the receipts in the sender's next observation.
        Outside a batch the paused non-blocking clock is required, and the
        call is a batch of its own.
        """
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        if self._check_finished():
            return self._make_terminal_output(params.agent_id)
        latest = self.bridge.get_latest_observation(params.agent_id) or {}
        info = (latest.get("available_actions") or {}).get("can_send_message") or {}
        try:
            plan = plan_message(
                params,
                episode_info=self.episode_info or {},
                agent_count=self._agent_count,
                tick=int(latest.get("tick", 0) or 0),
                bandwidth_remaining=info.get("bandwidth_remaining", 0),
                fauna_kinds=self.fauna is not None,
                corruption_kinds=getattr(self, "corruption", None) is not None,
            )
        except ValueError as exc:
            detail = f"Message not sent: {exc}."
            return ToolOutput(
                blocks=[TextBlock(text=detail)],
                metadata={
                    "action_result": "rejected",
                    "action_type": "send_message",
                    "acting_agent_id": int(params.agent_id),
                    "detail": detail,
                },
                reward=0.0,
                finished=False,
            )
        self._record_command(params.agent_id, plan.summary)
        entry = (int(params.agent_id), _MessageSend(plan))
        if self._dispatch_batch is not None:
            with self._action_lock:
                self._dispatch_batch.append(entry)
                index = len(self._dispatch_batch) - 1
            return ToolOutput(
                blocks=[TextBlock(text="Message queued in the open batch.")],
                metadata={
                    "deferred_dispatch": True,
                    "batch_index": index,
                    "acting_agent_id": int(params.agent_id),
                },
                reward=0.0,
                finished=False,
            )
        unavailable = self._require_manual_clock()
        if unavailable is not None:
            return unavailable
        self._dispatch_batch = [entry]
        return self.commit_dispatch_batch()[0]

    def _episode_rules_text(self) -> str:
        """The running episode's rules: the simulator's answer for its own
        resolved config (the actions this episode accepts, the mechanics it
        switches on with their numbers, the mode and goals), after the
        operating guide when one was generated for this episode. A sim that
        cannot produce rules says so after the guide; nothing static stands
        in for it."""
        raw = self.bridge.request_rules()
        try:
            rules = json.loads(raw)
        except ValueError:
            rules = None
        sections = []
        guide = getattr(self, "_episode_rulebook_text", None)
        if guide:
            sections.append(guide)
        if not isinstance(rules, dict) or rules.get("status") != "ok":
            error = (rules or {}).get("error") if isinstance(rules, dict) else None
            sections.append(
                "Rules unavailable for this episode: "
                f"{error or 'the simulator gave no rules'}."
            )
            return "\n\n".join(sections)
        rules.pop("status", None)
        sections.append(
            "EPISODE RULES (this episode's actions, enabled mechanics and goals, "
            "from the running simulator):\n" + json.dumps(rules, sort_keys=True)
        )
        return "\n\n".join(sections)

    @tool
    def get_rules(self, params: GetRulesParams) -> ToolOutput:
        """Retrieve the full game rules reference. Cached after first call. Use this to look up specific mechanics mid-episode."""
        if self._check_finished():
            return self._make_terminal_output()

        rules_text = self._episode_rules_text()
        return ToolOutput(
            blocks=[TextBlock(text=rules_text)],
            reward=0.0,
            finished=False,
        )


# -- Server entrypoint --

def run_server(host="0.0.0.0", port=8080):
    """Start the OpenReward server hosting the Thaw environment."""
    try:
        _install_streaming_progress_support()
        from openreward.environments import Server
        server = Server([ThawEnvironment])
        server.run(host=host, port=port)
    except ImportError:
        # Fallback for local testing without the full openreward package
        import uvicorn
        from fastapi import FastAPI
        app = FastAPI(title="Thaw OpenReward Environment")

        @app.get("/health")
        def health():
            return {"status": "ok"}

        uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()
