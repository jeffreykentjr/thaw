"""Thaw OpenReward environment server.

Wraps the thaw-sim Rust binary in an OpenReward Environment subclass,
translating HTTP tool calls into ZMQ actions and observations into
LLM-readable text.
"""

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

from pydantic import BaseModel, Field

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
from .reward import compute_step_reward, compute_terminal_reward
from . import tasks as task_module


_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_RULEBOOK_PATH = _PROJECT_ROOT / "rulebook.txt"
_SYNC_BLOCKING_ACTION_TYPES = {"move", "gather", "process", "build", "repair", "repel"}
_CURRENT_STREAM_TASK_ID: contextvars.ContextVar[str | None] = contextvars.ContextVar(
    "thaw_current_stream_task_id",
    default=None,
)
_STREAM_PROGRESS_CHANNELS: dict[str, tuple[asyncio.AbstractEventLoop, asyncio.Queue[str]]] = {}


def _load_rulebook_text() -> str:
    if not _RULEBOOK_PATH.exists():
        return ""
    return _RULEBOOK_PATH.read_text().strip()


def _normalize_action_name(name: str | None) -> str | None:
    if not name:
        return None
    normalized = name.strip().lower()
    return {
        "move": "move",
        "gather": "gather",
        "process": "process",
        "deposit": "deposit",
        "build": "build",
        "repair": "repair",
        "repel": "repel",
        "sendmessage": "send_message",
        "send_message": "send_message",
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


class MoveParams(BaseModel):
    """Move an agent toward a target position."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    target_x: float = Field(description="Target X coordinate")
    target_y: float = Field(description="Target Y coordinate")


class GatherParams(BaseModel):
    """Command an agent to gather from a resource node."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    resource_node: int = Field(description="Resource node ID to gather from")


class ProcessParams(BaseModel):
    """Command an agent to process a raw resource into goods."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    input_slot: int = Field(description="Inventory slot index containing raw resource")
    station: int = Field(description="Processing station ID")
    building_material: bool = Field(
        default=False,
        description="If true, produce BuildingMaterial instead of the normal processed good",
    )


class DepositParams(BaseModel):
    """Command an agent to deposit goods from inventory."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    target: int = Field(description="Target entity ID (outpost or extraction depot)")
    slot: int = Field(description="Inventory slot index to deposit from")


class BuildParams(BaseModel):
    """Command an agent to build a structure."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    structure_type: str = Field(description="'FieldStation' or 'CommRelay'")
    position_x: float = Field(description="Build position X coordinate")
    position_y: float = Field(description="Build position Y coordinate")


class RepairParams(BaseModel):
    """Command an agent to repair a damaged structure."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    target: int = Field(description="Structure entity ID to repair")


class RepelParams(BaseModel):
    """Command an agent to contribute to repelling a leviathan."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    zone: int = Field(description="Zone ID where the leviathan is")


class SendMessageParams(BaseModel):
    """Command an agent to send a message to teammates."""
    agent_id: int = Field(description="Agent to command (0 to agent_count-1)")
    message_type: str = Field(
        description=(
            "One of: resource_sighting, threat_alert, position_report, "
            "role_declaration, coordination_request, coordination_ack, "
            "inventory_report, warning"
        )
    )
    target: str = Field(
        description="'broadcast' to send to all, or 'agent:N' to send to agent N"
    )
    payload: dict = Field(
        description="Message payload fields (depend on message_type)"
    )


class GetRulesParams(BaseModel):
    """Retrieve the full game rules reference."""
    pass


# -- Message type translation --

_MESSAGE_TYPE_MAP = {
    "resource_sighting": "ResourceSighting",
    "threat_alert": "ThreatAlert",
    "position_report": "PositionReport",
    "role_declaration": "RoleDeclaration",
    "coordination_request": "CoordinationRequest",
    "coordination_ack": "CoordinationAck",
    "inventory_report": "InventoryReport",
    "warning": "Warning",
}


def _build_message_action(agent_id, message_type, target_str, payload):
    """Build a SendMessage Action dict from tool params."""
    # Parse target
    if target_str == "broadcast":
        target = "Broadcast"
    elif target_str.startswith("agent:"):
        target_agent = int(target_str.split(":")[1])
        target = {"Agent": target_agent}
    else:
        raise ValueError(f"Invalid target: {target_str}. Use 'broadcast' or 'agent:N'.")

    # Map message_type to serde variant name
    variant = _MESSAGE_TYPE_MAP.get(message_type)
    if variant is None:
        raise ValueError(
            f"Invalid message_type: {message_type}. "
            f"Must be one of: {', '.join(_MESSAGE_TYPE_MAP.keys())}"
        )

    # Build the message payload in the format the sim expects
    message = {
        "sender": agent_id,
        "tick": 0,  # sim fills this in
        "payload": {variant: payload},
    }

    return {
        "SendMessage": {
            "message": message,
            "target": target,
        }
    }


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
        self._finished = False
        self._terminal_reward = None
        self._terminal_obs_text = None
        self._action_lock = threading.Lock()
        self._synchronous = False
        self._prompt_variant = "default"
        self._condition_id = None
        self._grounded_observation = True
        self._include_send_message_in_observation = False
        self._legacy_early_game_hint = False

    def setup(self):
        """Start thaw-sim and register all agents."""
        config_name = self.task_spec.get("config", "standard")
        tick_rate = self.task_spec.get("tick_rate", 2)
        realtime = self.task_spec.get("realtime", True)
        synchronous = self.task_spec.get("synchronous", False)
        prompt_variant = self.task_spec.get("prompt_variant", "default")
        condition_id = self.task_spec.get("condition_id")
        grounded_observation = self.task_spec.get("grounded_observation", True)
        include_send_message_in_observation = self.task_spec.get("include_send_message_in_observation", False)
        legacy_early_game_hint = self.task_spec.get("legacy_early_game_hint", False)
        seed = self.task_spec.get("seed")
        self._tick_rate = tick_rate
        self._synchronous = synchronous
        self._prompt_variant = prompt_variant
        self._condition_id = condition_id
        self._grounded_observation = bool(grounded_observation)
        self._include_send_message_in_observation = bool(include_send_message_in_observation)
        self._legacy_early_game_hint = bool(legacy_early_game_hint)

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
        prompt_text = format_initial_prompt(
            all_obs,
            self.episode_info,
            grounded=self._grounded_observation,
            include_send_message=self._include_send_message_in_observation,
            legacy_early_game_hint=self._legacy_early_game_hint,
        )
        header_lines = []
        if self._condition_id:
            header_lines.append(f"EXPERIMENT CONDITION: {self._condition_id}")
        header_lines.append(
            f"PROMPT VARIANT: {self._prompt_variant} | EXECUTION MODE: "
            f"{'synchronous' if self._synchronous else 'continuous'}"
        )
        if self._prompt_variant == "sop":
            rulebook = _load_rulebook_text()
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

    def _check_finished(self):
        """Check if the episode has ended. Returns True if finished."""
        if self._finished:
            return True

        # Check bridge episode_finished flag (set by background drain thread)
        if self.bridge and self.bridge.episode_finished:
            self._finalize_episode()
            return True

        # Check if sim process died
        if self.sim and self.sim.process and self.sim.process.poll() is not None:
            self._finished = True
            self._terminal_reward = 0.0
            self._terminal_obs_text = "Simulation process terminated unexpectedly."
            return True

        return False

    def _finalize_episode(self):
        """Cache terminal state when episode ends."""
        self._finished = True
        terminal_data = self.bridge.terminal_data
        if terminal_data:
            self._terminal_reward = compute_terminal_reward(terminal_data)
        else:
            self._terminal_reward = 0.0

        # Build terminal observation text
        all_obs = self.bridge.get_all_latest()
        if all_obs:
            obs_text = format_observation(
                0, next(iter(all_obs.values())), all_obs,
                self.episode_info,
                self.last_command_tick,
                grounded=self._grounded_observation,
                include_send_message=self._include_send_message_in_observation,
            )
            outcome = terminal_data.get("outcome", "unknown") if terminal_data else "unknown"
            self._terminal_obs_text = (
                f"{obs_text}\n\n"
                f"EPISODE ENDED: {outcome}\n"
                f"Terminal reward: {self._terminal_reward:.3f}"
            )
        else:
            self._terminal_obs_text = "Episode ended. No final observations available."

    def _make_terminal_output(self):
        """Return ToolOutput for a finished episode."""
        metadata = None
        if self.bridge and self.bridge.terminal_data:
            metadata = dict(self.bridge.terminal_data)
            metadata["config"] = self.task_spec.get("config", "standard")
            metadata["tick_rate"] = self._tick_rate
            metadata["prompt_variant"] = self._prompt_variant
            metadata["synchronous"] = self._synchronous
            if self._condition_id is not None:
                metadata["condition_id"] = self._condition_id
        else:
            # Sim finished without sending a proper terminal state (e.g. it
            # died mid-cascade). Populate minimal metadata with whatever
            # observability we have so downstream summaries aren't blank.
            metadata = {
                "outcome": "died_unexpectedly",
                "config": self.task_spec.get("config", "standard"),
                "tick_rate": self._tick_rate,
                "prompt_variant": self._prompt_variant,
                "synchronous": self._synchronous,
            }
            try:
                all_obs = self.bridge.get_all_latest() if self.bridge else {}
                if all_obs:
                    max_tick = max(
                        (obs.get("tick", 0) for obs in all_obs.values()),
                        default=0,
                    )
                    metadata["survival_ticks"] = max_tick
                    bs = next(iter(all_obs.values())).get("base_status", {})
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
                # Don't let metadata synthesis take down the terminal path,
                # but surface the failure so bridge/obs regressions don't
                # hide behind a silently-empty terminal summary.
                print(
                    f"warn: terminal metadata synthesis failed: {e!r}",
                    file=sys.stderr,
                )
        return ToolOutput(
            blocks=[TextBlock(text=self._terminal_obs_text or "Episode ended.")],
            metadata=metadata,
            reward=self._terminal_reward or 0.0,
            finished=True,
        )

    def _validate_agent_id(self, agent_id):
        """Raise ValueError if agent_id is out of range."""
        if agent_id < 0 or agent_id >= self._agent_count:
            raise ValueError(
                f"agent_id {agent_id} out of range [0, {self._agent_count})"
            )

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

        self._validate_agent_id(agent_id)

        with self._action_lock:
            prev_obs = self.bridge.get_latest_observation(agent_id)
            tick_before = prev_obs.get("tick", 0) if prev_obs else 0
            prev_tick = tick_before
            requested_action = _requested_action_name(action)
            block_until_complete = (
                self._synchronous and requested_action in _SYNC_BLOCKING_ACTION_TYPES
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

                poll_timeout = max(2.0, 3.0 / max(self._tick_rate, 1))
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
                if result != "pending" or executed != requested_action:
                    break

            all_obs = self.bridge.get_all_latest()

            if self._check_finished():
                return self._make_terminal_output()

            agent_obs = all_obs.get(agent_id, {})
            obs_text = format_observation(
                agent_id, agent_obs, all_obs,
                self.episode_info,
                self.last_command_tick,
                grounded=self._grounded_observation,
                include_send_message=self._include_send_message_in_observation,
            )

            reward = compute_step_reward(self.prev_all_obs, all_obs)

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
            }

        return ToolOutput(
            blocks=[TextBlock(text=obs_text)],
            metadata=metadata,
            reward=reward,
            finished=False,
        )

    # -- Tools --

    @tool
    def observe(self, params: ObserveParams) -> ToolOutput:
        """Observe an agent's current state without taking an action. Free to call -- does not consume a tick or send any action to the sim. Use this to survey your team before deciding what to do."""
        with self._action_lock:
            if self._check_finished():
                return self._make_terminal_output()

        self._validate_agent_id(params.agent_id)

        all_obs = self.bridge.get_all_latest()
        agent_obs = all_obs.get(params.agent_id, {})

        obs_text = format_observation(
            params.agent_id, agent_obs, all_obs,
            self.episode_info,
            self.last_command_tick,
            grounded=self._grounded_observation,
            include_send_message=self._include_send_message_in_observation,
        )

        # Observation-only: no reward delta, just return current state
        return ToolOutput(
            blocks=[TextBlock(text=obs_text)],
            reward=0.0,
            finished=False,
        )

    @tool
    async def move_to(self, params: MoveParams) -> ToolOutput:
        """Command an agent to move toward a target position. In continuous mode this may return a pending in-progress state; in synchronous mode it blocks until the move resolves. Movement costs energy and terrain affects movement speed."""
        return await self._execute_action_async(params.agent_id, {
            "Move": {"target": {"x": params.target_x, "y": params.target_y}}
        })

    @tool
    async def gather(self, params: GatherParams) -> ToolOutput:
        """Command an agent to gather from a resource node. Takes 15 ticks. In continuous mode this may return pending; in synchronous mode it blocks until the gather resolves. The agent must be within gather range of the node."""
        return await self._execute_action_async(params.agent_id, {
            "Gather": {"resource_node": params.resource_node}
        })

    @tool
    async def process(self, params: ProcessParams) -> ToolOutput:
        """Command an agent to process a raw resource into goods at a station. Takes 30 ticks. In continuous mode this may return pending; in synchronous mode it blocks until the action resolves. GeothermalOre -> HeatCell, CryoCrystal -> FuelRod, XenofloraSample -> FilterCompound. Set building_material=true to produce BuildingMaterial instead."""
        return await self._execute_action_async(params.agent_id, {
            "Process": {
                "input_slot": params.input_slot,
                "station": params.station,
                "building_material": params.building_material,
            }
        })

    @tool
    async def deposit(self, params: DepositParams) -> ToolOutput:
        """Command an agent to deposit goods from inventory into the outpost or extraction depot. Instant action. Depositing refills the corresponding subsystem buffer."""
        return await self._execute_action_async(params.agent_id, {
            "Deposit": {"target": params.target, "slot": params.slot}
        })

    @tool
    async def build(self, params: BuildParams) -> ToolOutput:
        """Command an agent to build a structure. FieldStation (60 ticks, 1 remote processing slot) or CommRelay (30 ticks, extends communication range). In continuous mode this may return pending; in synchronous mode it blocks until the action resolves. Requires BuildingMaterial in inventory."""
        return await self._execute_action_async(params.agent_id, {
            "Build": {
                "structure_type": params.structure_type,
                "position": {"x": params.position_x, "y": params.position_y},
            }
        })

    @tool
    async def repair(self, params: RepairParams) -> ToolOutput:
        """Command an agent to repair a damaged structure. In continuous mode this may return pending; in synchronous mode it blocks until the repair resolves. Consumes BuildingMaterial from inventory."""
        return await self._execute_action_async(params.agent_id, {
            "Repair": {"target": params.target}
        })

    @tool
    async def repel(self, params: RepelParams) -> ToolOutput:
        """Command an agent to contribute to repelling a leviathan in a zone. In continuous mode this may return pending; in synchronous mode it blocks until the action resolves. Requires 3 agents contributing within a time window to succeed."""
        return await self._execute_action_async(params.agent_id, {
            "Repel": {"zone": params.zone}
        })

    @tool(shared=False)
    async def send_message(self, params: SendMessageParams) -> ToolOutput:
        """Command an agent to send a message to teammates. Costs bandwidth. Message types: resource_sighting, threat_alert, position_report, role_declaration, coordination_request, coordination_ack, inventory_report, warning. Target: 'broadcast' or 'agent:N'."""
        try:
            action = _build_message_action(
                params.agent_id, params.message_type,
                params.target, params.payload,
            )
        except ValueError as e:
            return ToolOutput(
                blocks=[TextBlock(text=f"Invalid message parameters: {e}")],
                reward=-0.01,
                finished=False,
            )
        return await self._execute_action_async(params.agent_id, action)

    @tool
    def get_rules(self, params: GetRulesParams) -> ToolOutput:
        """Retrieve the full game rules reference. Cached after first call. Use this to look up specific mechanics mid-episode."""
        if self._check_finished():
            return self._make_terminal_output()

        rules_text = self.bridge.request_rules()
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
