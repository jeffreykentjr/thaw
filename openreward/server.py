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

from .sim_manager import SimManager
from .zmq_bridge import ZmqBridge
from .observation import format_observation, format_initial_prompt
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
_SYNC_BLOCKING_ACTION_TYPES = {"move", "gather", "process", "repel"}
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
        "repel": "repel",
        "noop": "noop",
    }.get(normalized, normalized)


def _requested_action_name(action) -> str | None:
    if isinstance(action, str):
        return _normalize_action_name(action)
    if isinstance(action, dict) and action:
        return _normalize_action_name(next(iter(action)))
    return None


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


class DepositParams(BaseModel):
    """Command an agent to deposit goods from inventory."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    target: int = Field(description="Target entity ID (outpost)")
    slot: int = Field(description="Inventory slot index to deposit from")


class RepelParams(BaseModel):
    """Command an agent to contribute to repelling a leviathan."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    zone: int = Field(description="Zone ID where the leviathan is")


class GetRulesParams(BaseModel):
    """Retrieve the full game rules reference."""
    pass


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
        self._condition_id = None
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

    def commanded_target_zones(self) -> dict[int, int]:
        """Read-only copy of each agent's currently active Move destination."""
        if self.bridge is not None:
            self._reconcile_commanded_target_zones(
                self.bridge.get_all_latest() or {}
            )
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
            active = action == "move" and result in ("started", "pending")
            if arrived or not active:
                self._commanded_target_zones.pop(aid, None)

    def command_history(self) -> list[tuple[int, int, str]]:
        """Read-only copy of the recent command log (tick, agent_id, summary)."""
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
        self._rulebook_text = (
            _generate_rulebook_text(config_name) or _load_rulebook_text()
        )

        # Wait briefly for first observations to arrive
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline:
            if self.bridge.get_all_latest():
                break
            time.sleep(0.05)

    def teardown(self):
        """Stop sim and clean up."""
        if self.bridge:
            self.bridge.close()
        if self.sim:
            self.sim.stop()

    def get_prompt(self):
        """Return initial observations and game summary."""
        all_obs = self.bridge.get_all_latest()
        self.prev_all_obs = all_obs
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
        )
        header_lines = []
        if self._condition_id:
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
        all_obs = self.bridge.get_all_latest()
        if all_obs:
            obs_text = format_observation(
                0, next(iter(all_obs.values())), all_obs,
                self.episode_info,
                self.last_command_tick,
                grounded=self._grounded_observation,
                commanded_targets=self.commanded_target_zones(),
                recent_commands=list(self._command_history),
                )
            outcome = (
                terminal_data.get("outcome", "unknown")
                if terminal_data is not None
                else "infrastructure_error"
            )
            self._terminal_obs_text = (
                f"{obs_text}\n\n"
                f"EPISODE ENDED: {outcome}\n"
                f"Terminal reward: {self._terminal_reward:.3f}"
            )
        else:
            self._terminal_obs_text = "Episode ended. No final observations available."

    def _make_terminal_output(self):
        """Return ToolOutput for a finished episode.

        The terminal reward is latched (A4): emitted exactly once, 0.0 on every
        subsequent call, so a harness that issues an extra tool call after
        `finished` cannot double-count it.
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
        return ToolOutput(
            blocks=[TextBlock(text=self._terminal_obs_text or "Episode ended.")],
            metadata=metadata,
            reward=reward,
            finished=True,
        )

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
        if self._check_finished():
            return self._make_terminal_output()

        # agent_id validation is now performed by each calling tool method
        # (move_to / gather / process / deposit / repel) BEFORE entering
        # _execute_action_async, so an out-of-range id returns a clean
        # tool-error response rather than crashing through OR's SSE layer.
        # See _agent_id_error_tool_out for the rationale.

        with self._action_lock:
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

                poll_timeout = compute_poll_timeout(self._tick_rate)
                deadline = time.monotonic() + poll_timeout
                while time.monotonic() < deadline:
                    curr_obs = self.bridge.get_latest_observation(agent_id)
                    if curr_obs and curr_obs.get("tick", 0) > prev_tick:
                        prev_tick = curr_obs.get("tick", 0)
                        break
                    if self._check_finished():
                        return self._make_terminal_output()
                    time.sleep(0.01)

                if self._check_finished():
                    return self._make_terminal_output()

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
                return self._make_terminal_output()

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
                self.prev_all_obs.get(agent_id) if self.prev_all_obs else None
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
            if requested_action == "deposit" and new_result == "success":
                # Reconstruct the intended deposit from the agent's prior
                # inventory snapshot vs current.
                # INVARIANT: a successful deposit fully clears the slot
                # (sim/systems/simulation.rs deposit handler atomically
                # consumes the entire stack on Success). If partial-deposit
                # semantics are ever introduced, this prev-slot vs curr-slot
                # diff under-counts the actual transferred quantity and the
                # buffer-fraction math below would silently mis-attribute.
                deposit_intents = []
                prev_inv = (
                    (prev_agent_obs or {}).get("self_state", {}) or {}
                ).get("inventory") or []
                curr_inv = (
                    agent_obs.get("self_state", {}) or {}
                ).get("inventory") or []
                for p, c in zip(prev_inv, curr_inv):
                    p_type = p.get("item_type") if p else None
                    c_type = c.get("item_type") if c else None
                    if p_type and not c_type:
                        deposit_intents.append(
                            (agent_id, p_type, p.get("quantity", 0))
                        )
                if deposit_intents:
                    prev_obs_any = next(iter(self.prev_all_obs.values())) \
                        if self.prev_all_obs else {}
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

            obs_text = format_observation(
                agent_id, agent_obs, all_obs,
                self.episode_info,
                self.last_command_tick,
                grounded=self._grounded_observation,
                commanded_targets=self.commanded_target_zones(),
                recent_commands=list(self._command_history),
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

        return ToolOutput(
            blocks=[TextBlock(text=obs_text)],
            metadata=metadata,
            reward=reward,
            finished=False,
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

        target_tick = tick_before + count
        deadline = time.monotonic() + compute_poll_timeout(self._tick_rate)
        while time.monotonic() < deadline:
            current = self.bridge.get_latest_observation(agent_id) or {}
            current_tick = int(current.get("tick", tick_before))
            if current_tick >= target_tick or self.bridge.episode_finished:
                return max(0, current_tick - tick_before)
            time.sleep(0.01)
        current = self.bridge.get_latest_observation(agent_id) or {}
        current_tick = int(current.get("tick", tick_before))
        if current_tick <= tick_before and not self.bridge.episode_finished:
            raise RuntimeError(
                f"advance_ticks produced no fresh observation for agent {agent_id}"
            )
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
        if self._check_finished():
            terminal = self._make_terminal_output()
            metadata = dict(terminal.metadata or {})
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
        obs_text = format_observation(
            agent_id,
            agent_obs,
            all_obs,
            self.episode_info,
            self.last_command_tick,
            grounded=self._grounded_observation,
            commanded_targets=self.commanded_target_zones(),
            recent_commands=list(self._command_history),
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
                return self._make_terminal_output()

        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)

        all_obs = self.bridge.get_all_latest()
        agent_obs = all_obs.get(params.agent_id, {})

        obs_text = format_observation(
            params.agent_id, agent_obs, all_obs,
            self.episode_info,
            self.last_command_tick,
            grounded=self._grounded_observation,
            commanded_targets=self.commanded_target_zones(),
            recent_commands=list(self._command_history),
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
            if self._check_finished():
                return self._make_terminal_output()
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
            if self._check_finished():
                return self._make_terminal_output()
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
                if self.bridge.episode_finished:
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
        if chosen_label and result.blocks:
            existing = result.blocks[0].text or ""
            header = f"Gather dispatched: agent {params.agent_id} on {chosen_label}."
            result.blocks[0] = TextBlock(text=header + "\n\n" + existing)
        return result

    @tool
    async def process(self, params: ProcessParams) -> ToolOutput:
        """Command an agent to process a raw resource into goods at a station. Takes the configured process duration (see the Action scale line in the prompt; doubles when power is offline). In continuous mode this may return pending; in synchronous mode it blocks until the action resolves. GeothermalOre -> HeatCell, CryoCrystal -> FuelRod, XenofloraSample -> FilterCompound."""
        try:
            self._validate_agent_id(params.agent_id)
        except ValueError as exc:
            return self._agent_id_error_tool_out(exc)
        self._record_command(
            params.agent_id,
            f"process(slot={params.input_slot}, station={params.station})",
        )
        return await self._execute_action_async(params.agent_id, {
            "Process": {
                "input_slot": params.input_slot,
                "station": params.station,
                "building_material": False,
            }
        })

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

    @tool
    def get_rules(self, params: GetRulesParams) -> ToolOutput:
        """Retrieve the full game rules reference. Cached after first call. Use this to look up specific mechanics mid-episode."""
        if self._check_finished():
            return self._make_terminal_output()

        rules_text = self._rulebook_text or self.bridge.request_rules()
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
