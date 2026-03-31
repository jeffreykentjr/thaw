#!/usr/bin/env python3
"""Vanilla LLM baseline agent for Thaw. Uses local LM Studio (Qwen 3.5) for decisions."""

import argparse
import json
import re
import sys
import time
from pathlib import Path

# Add project root to path so openreward imports work.
_project_root = str(Path(__file__).resolve().parents[2])
_tools_root = str(Path(__file__).resolve().parents[1])
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
if _tools_root not in sys.path:
    sys.path.insert(0, _tools_root)

from openai import OpenAI

from openreward.server import (
    ThawEnvironment,
    ObserveParams,
    MoveParams,
    GatherParams,
    ProcessParams,
    DepositParams,
    BuildParams,
    RepairParams,
    RepelParams,
    SendMessageParams,
    GetRulesParams,
)
from trace_schema import build_trace_entry


# -- OpenAI function-calling tool definitions --

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "observe",
            "description": (
                "Observe an agent's current state. Free, no action consumed. "
                "Use this to survey your team before deciding what to do."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to observe (0-3)",
                    },
                },
                "required": ["agent_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "move_to",
            "description": (
                "Move an agent toward a target position. "
                "Movement is continuous and costs energy. Terrain affects speed."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "target_x": {
                        "type": "number",
                        "description": "Target X coordinate",
                    },
                    "target_y": {
                        "type": "number",
                        "description": "Target Y coordinate",
                    },
                },
                "required": ["agent_id", "target_x", "target_y"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "gather",
            "description": (
                "Command an agent to gather from a resource node. "
                "Takes 15 ticks. Agent must be within gather range of the node."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "resource_node": {
                        "type": "integer",
                        "description": "Resource node ID to gather from",
                    },
                },
                "required": ["agent_id", "resource_node"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "process",
            "description": (
                "Process a raw resource into goods at a station. Takes 30 ticks. "
                "GeothermalOre -> HeatCell, CryoCrystal -> FuelRod, "
                "XenofloraSample -> FilterCompound. "
                "Set building_material=true to produce BuildingMaterial instead."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "input_slot": {
                        "type": "integer",
                        "description": "Inventory slot index containing raw resource",
                    },
                    "station": {
                        "type": "integer",
                        "description": "Processing station ID",
                    },
                    "building_material": {
                        "type": "boolean",
                        "description": (
                            "If true, produce BuildingMaterial instead of the "
                            "normal processed good"
                        ),
                    },
                },
                "required": ["agent_id", "input_slot", "station"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "deposit",
            "description": (
                "Deposit goods from inventory into the outpost or extraction depot. "
                "Instant action. Depositing refills the corresponding subsystem buffer."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "target": {
                        "type": "integer",
                        "description": "Target entity ID (outpost or extraction depot)",
                    },
                    "slot": {
                        "type": "integer",
                        "description": "Inventory slot index to deposit from",
                    },
                },
                "required": ["agent_id", "target", "slot"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "build",
            "description": (
                "Build a structure. FieldStation (60 ticks, 1 remote processing slot) "
                "or CommRelay (30 ticks, extends communication range). "
                "Requires BuildingMaterial in inventory."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "structure_type": {
                        "type": "string",
                        "enum": ["FieldStation", "CommRelay"],
                        "description": "'FieldStation' or 'CommRelay'",
                    },
                    "position_x": {
                        "type": "number",
                        "description": "Build position X coordinate",
                    },
                    "position_y": {
                        "type": "number",
                        "description": "Build position Y coordinate",
                    },
                },
                "required": ["agent_id", "structure_type", "position_x", "position_y"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "repair",
            "description": (
                "Repair a damaged structure. Consumes BuildingMaterial from inventory."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "target": {
                        "type": "integer",
                        "description": "Structure entity ID to repair",
                    },
                },
                "required": ["agent_id", "target"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "repel",
            "description": (
                "Contribute to repelling a leviathan in a zone. "
                "Requires 3 agents contributing within a time window to succeed."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "zone": {
                        "type": "integer",
                        "description": "Zone ID where the leviathan is",
                    },
                },
                "required": ["agent_id", "zone"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_message",
            "description": (
                "Send a message to teammates. Costs bandwidth. "
                "Message types: resource_sighting, threat_alert, position_report, "
                "role_declaration, coordination_request, coordination_ack, "
                "inventory_report, warning. "
                "Target: 'broadcast' or 'agent:N'."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "agent_id": {
                        "type": "integer",
                        "description": "Agent to command (0-3)",
                    },
                    "message_type": {
                        "type": "string",
                        "enum": [
                            "resource_sighting",
                            "threat_alert",
                            "position_report",
                            "role_declaration",
                            "coordination_request",
                            "coordination_ack",
                            "inventory_report",
                            "warning",
                        ],
                        "description": "Type of message to send",
                    },
                    "target": {
                        "type": "string",
                        "description": "'broadcast' to send to all, or 'agent:N' to send to agent N",
                    },
                    "payload": {
                        "type": "object",
                        "description": "Message payload fields (depend on message_type)",
                    },
                },
                "required": ["agent_id", "message_type", "target", "payload"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_rules",
            "description": (
                "Retrieve the full game rules reference. "
                "Use this to look up specific mechanics mid-episode."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
]


# -- Tool dispatch --

_DISPATCH = {
    "observe": lambda env, args: env.observe(ObserveParams(**args)),
    "move_to": lambda env, args: env.move_to(MoveParams(**args)),
    "gather": lambda env, args: env.gather(GatherParams(**args)),
    "process": lambda env, args: env.process(ProcessParams(**args)),
    "deposit": lambda env, args: env.deposit(DepositParams(**args)),
    "build": lambda env, args: env.build(BuildParams(**args)),
    "repair": lambda env, args: env.repair(RepairParams(**args)),
    "repel": lambda env, args: env.repel(RepelParams(**args)),
    "send_message": lambda env, args: env.send_message(SendMessageParams(**args)),
    "get_rules": lambda env, args: env.get_rules(GetRulesParams()),
}


def dispatch_tool_call(env, name, args):
    """Execute a tool call on the environment. Returns (ToolOutput, text)."""
    fn = _DISPATCH.get(name)
    if fn is None:
        return None, f"Unknown tool: {name}"
    result = fn(env, args)
    text = result.blocks[0].text if result.blocks else "(no output)"
    return result, text


# -- Context management --

# Conservative chars-per-token ratio for Thaw's dense numeric/coordinate content.
# Thaw observations contain coordinates, IDs, and short tokens that tokenize
# closer to 1:1 with characters than typical English prose (~3.5).
CHARS_PER_TOKEN = 2.5

class RollingSummary:
    """Rolling buffer of recent action summaries."""

    def __init__(self, max_chars=500):
        self.max_chars = max_chars
        self.buffer = ""

    def update(self, step, tick, action_name, agent_id, outcome_snippet):
        line = f"[t{tick}] agent{agent_id}:{action_name}->{outcome_snippet[:40]}\n"
        self.buffer += line
        if len(self.buffer) > self.max_chars:
            self.buffer = self.buffer[-self.max_chars:]

    def as_text(self):
        return self.buffer.strip()


class ContextManager:
    """Token-budget-aware message history manager."""

    def __init__(self, max_tokens, system_message):
        self.max_tokens = max_tokens
        self.system_msg = {"role": "system", "content": system_message}
        self.system_tokens = self._estimate_tokens(system_message)
        self.summary = RollingSummary()
        self.messages = []  # excludes system msg and summary

    def _estimate_tokens(self, text):
        """Conservative token estimate for dense numeric/coordinate content."""
        if not text:
            return 0
        return max(1, int(len(str(text)) / CHARS_PER_TOKEN))

    def add_message(self, msg):
        """Add a message to history."""
        self.messages.append(msg)
        self._trim_to_budget()

    def get_messages(self):
        """Return full message list for API call."""
        result = [self.system_msg]
        summary_text = self.summary.as_text()
        if summary_text:
            result.append({"role": "user", "content": f"ACTION HISTORY (recent):\n{summary_text}"})
        result.extend(self.messages)
        return result

    def available_budget_for_content(self):
        """Return estimated tokens remaining for new content (e.g. observation truncation)."""
        used = self._total_tokens()
        remaining = self.max_tokens - used
        # Reserve some headroom for the model's response and message overhead
        return max(200, remaining - 500)

    def _trim_to_budget(self):
        """Trim messages to fit within token budget."""
        # Always keep: system + summary + last 4 messages (2 tool call/result pairs)
        min_keep = 4

        while len(self.messages) > min_keep:
            total = self._total_tokens()
            if total <= self.max_tokens:
                break
            # Find first safe trim point (don't orphan tool results)
            trim_idx = 0
            while trim_idx < len(self.messages) - min_keep:
                if self.messages[trim_idx].get("role") == "tool":
                    trim_idx += 1  # skip orphaned tool results
                else:
                    break
            if trim_idx >= len(self.messages) - min_keep:
                break
            self.messages.pop(trim_idx)

        # If still over budget, truncate tool result contents
        if self._total_tokens() > self.max_tokens:
            for msg in self.messages[:-min_keep]:
                if msg.get("role") == "tool" and len(msg.get("content", "")) > 400:
                    msg["content"] = msg["content"][:400] + "\n[truncated]"

    def _total_tokens(self):
        total = self.system_tokens
        summary_text = self.summary.as_text()
        if summary_text:
            total += self._estimate_tokens(summary_text) + 20  # overhead
        for msg in self.messages:
            content = msg.get("content") or ""
            total += self._estimate_tokens(content) + 10  # message overhead
            # Tool calls have arguments too
            for tc in msg.get("tool_calls", []):
                total += self._estimate_tokens(tc.get("function", {}).get("arguments", ""))
        return total


# -- Per-step JSONL logging --

class StepLogger:
    """Writes per-step records to a JSONL file for post-hoc analysis."""

    def __init__(self, path):
        self.path = path
        self.fh = open(path, "w")

    def log(self, step, tick_before, tick_after, action_name, agent_id, tokens_prompt,
            tokens_completion, context_messages, context_est_tokens, action_valid,
            wall_clock_ms, tool_call_json, llm_reasoning, reward, model, config,
            seed, prompt_variant, synchronous, condition_id, *,
            action_result=None, terminal=False, buffer_snapshot=None,
            final_corruption_state=None, extra=None):
        record = build_trace_entry(
            source="local_llm",
            model=model,
            config=config,
            seed=seed,
            condition_id=condition_id,
            prompt_variant=prompt_variant,
            synchronous=synchronous,
            step=step,
            tick_before=tick_before,
            tick_after=tick_after,
            agent_id=agent_id,
            action_name=action_name,
            tool_args=tool_call_json,
            action_valid=action_valid,
            action_result=action_result,
            wall_clock_ms=wall_clock_ms,
            reward=reward,
            terminal=terminal,
            buffer_snapshot=buffer_snapshot,
            final_corruption_state=final_corruption_state,
            llm_reasoning=llm_reasoning,
            extra={
                "tokens_prompt": tokens_prompt,
                "tokens_completion": tokens_completion,
                "context_messages": context_messages,
                "context_est_tokens": context_est_tokens,
                **(extra or {}),
            },
        )
        self.fh.write(json.dumps(record) + "\n")
        self.fh.flush()

    def close(self):
        self.fh.close()


# -- LM Studio client --

def check_lm_studio(base_url):
    """Check if LM Studio is responding."""
    import urllib.request
    import urllib.error
    url = base_url.rstrip("/")
    if url.endswith("/v1"):
        url = url[:-3]
    health_url = url + "/v1/models"
    try:
        req = urllib.request.Request(health_url, method="GET")
        urllib.request.urlopen(req, timeout=3)
        return True
    except (urllib.error.URLError, OSError):
        return False


def build_system_message(initial_prompt):
    """Build the system message from the initial prompt."""
    strategy = (
        "\n\nSTRATEGY HINTS:\n"
        "- First observe all agents to understand the current state.\n"
        "- Prioritize keeping subsystem buffers from emptying. "
        "Check which buffer is lowest and gather/process/deposit that resource first.\n"
        "- Assign agents to different resource types for parallelism.\n"
        "- The resource chain is: gather raw -> process at station -> deposit at outpost.\n"
        "- Keep agents near the outpost zone for energy regeneration.\n"
        "- Watch for fauna threats and low energy.\n"
        "- Call one tool at a time. Each tool call commands one agent."
    )
    return initial_prompt + strategy


def run_agent(args):
    """Run the LLM baseline agent."""
    # Check LM Studio
    if not check_lm_studio(args.base_url):
        print(f"ERROR: LM Studio not responding at {args.base_url}")
        print("Start LM Studio and load a model, then retry.")
        sys.exit(1)

    client = OpenAI(base_url=args.base_url, api_key="lm-studio")

    # Create and start environment
    task_spec = {
        "config": args.config,
        "tick_rate": args.tick_rate,
        "synchronous": args.synchronous,
        "prompt_variant": args.prompt_variant,
    }
    if args.seed is not None:
        task_spec["seed"] = args.seed
    if args.condition_id:
        task_spec["condition_id"] = args.condition_id
    env = ThawEnvironment(task_spec=task_spec)

    print(f"Starting environment: config={args.config} tick_rate={args.tick_rate}")
    env.setup()

    # Set up step logger
    step_log_path = args.step_log
    if step_log_path is None:
        seed_str = str(args.seed) if args.seed is not None else "none"
        ts = int(time.time())
        safe_model = args.model.replace("/", "_")
        step_log_path = f"llm_steps_{safe_model}_{args.config}_s{seed_str}_{ts}.jsonl"
    step_logger = None

    try:
        step_logger = StepLogger(step_log_path)
        print(f"Step log: {step_log_path}")
        # Get initial prompt
        prompt_blocks = env.get_prompt()
        initial_prompt = prompt_blocks[0].text

        system_msg = build_system_message(initial_prompt)
        ctx = ContextManager(args.context_limit, system_msg)

        # Initial user message
        ctx.add_message({
            "role": "user",
            "content": (
                "The episode has started. Observe all your agents first, "
                "then begin gathering and processing resources to keep the "
                "outpost alive. Call one tool at a time."
            ),
        })

        total_reward = 0.0
        step = 0
        finished = False
        wall_start = time.monotonic()
        wall_budget = args.wall_timeout
        last_tick = 0

        def current_buffer_snapshot():
            if not env.bridge:
                return None
            all_obs = env.bridge.get_all_latest()
            if not all_obs:
                return None
            first = next(iter(all_obs.values()))
            return first.get("base_status")

        def current_corruption_state():
            if not env.bridge:
                return None
            all_obs = env.bridge.get_all_latest()
            states = {}
            for aid, obs in sorted(all_obs.items()):
                ss = obs.get("self_state") or {}
                states[str(aid)] = {
                    "corruption_phase": ss.get("corruption_phase"),
                    "biosphere_exposure": round(float(ss.get("biosphere_exposure", 0.0)), 6),
                }
            return states or None

        while step < args.max_steps and not finished:
            # Check wall-clock budget
            elapsed = time.monotonic() - wall_start
            if wall_budget and elapsed >= wall_budget:
                print(f"\n  Wall-clock budget reached ({wall_budget}s)")
                # Capture final state
                for aid in range(env._agent_count):
                    env.observe(ObserveParams(agent_id=aid))
                break

            # Call LLM
            step_wall_start = time.monotonic()
            try:
                api_messages = ctx.get_messages()
                response = client.chat.completions.create(
                    model=args.model,
                    messages=api_messages,
                    tools=TOOLS,
                    tool_choice="auto",
                )
            except Exception as e:
                print(f"  LLM API error: {e}")
                time.sleep(1)
                continue

            choice = response.choices[0]
            assistant_msg = choice.message

            # Extract token usage from response
            usage = response.usage
            tokens_prompt = usage.prompt_tokens if usage else 0
            tokens_completion = usage.completion_tokens if usage else 0

            # If no tool call, re-prompt
            if not assistant_msg.tool_calls:
                text = assistant_msg.content or ""
                if text:
                    print(f"  [{step}] LLM thinking: {text[:120]}")
                ctx.add_message({"role": "assistant", "content": text})
                ctx.add_message({
                    "role": "user",
                    "content": "Please choose a tool to call.",
                })
                step_wall_ms = (time.monotonic() - step_wall_start) * 1000
                step_logger.log(
                    step=step, tick_before=last_tick, tick_after=last_tick, action_name="thinking",
                    agent_id=-1, tokens_prompt=tokens_prompt,
                    tokens_completion=tokens_completion,
                    context_messages=len(api_messages),
                    context_est_tokens=ctx._total_tokens(),
                    action_valid=False, wall_clock_ms=round(step_wall_ms, 1),
                    tool_call_json=None, llm_reasoning=text[:200],
                    reward=0.0, model=args.model, config=args.config,
                    seed=args.seed, prompt_variant=args.prompt_variant,
                    synchronous=args.synchronous, condition_id=args.condition_id,
                    action_result="no_tool_call", terminal=False,
                    buffer_snapshot=current_buffer_snapshot(),
                    final_corruption_state=current_corruption_state(),
                )
                step += 1
                continue

            # Build the assistant message for the conversation
            tool_calls_serialized = []
            for tc in assistant_msg.tool_calls:
                tool_calls_serialized.append({
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    },
                })
            ctx.add_message({
                "role": "assistant",
                "content": assistant_msg.content,
                "tool_calls": tool_calls_serialized,
            })

            # Execute each tool call
            for tc in assistant_msg.tool_calls:
                name = tc.function.name
                try:
                    tool_args = json.loads(tc.function.arguments)
                except json.JSONDecodeError as e:
                    error_text = f"Invalid JSON in tool arguments: {e}"
                    print(f"  [{step}] {name} -> JSON error")
                    ctx.add_message({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": error_text,
                    })
                    step_wall_ms = (time.monotonic() - step_wall_start) * 1000
                    step_logger.log(
                        step=step, tick_before=last_tick, tick_after=last_tick, action_name=name,
                        agent_id=-1,
                        tokens_prompt=tokens_prompt,
                        tokens_completion=tokens_completion,
                        context_messages=len(api_messages),
                        context_est_tokens=ctx._total_tokens(),
                        action_valid=False, wall_clock_ms=round(step_wall_ms, 1),
                        tool_call_json=tc.function.arguments,
                        llm_reasoning=assistant_msg.content or "",
                        reward=0.0, model=args.model, config=args.config,
                        seed=args.seed, prompt_variant=args.prompt_variant,
                        synchronous=args.synchronous, condition_id=args.condition_id,
                        action_result="invalid_json", terminal=False,
                        buffer_snapshot=current_buffer_snapshot(),
                        final_corruption_state=current_corruption_state(),
                    )
                    step += 1
                    continue

                try:
                    result, text = dispatch_tool_call(env, name, tool_args)
                except Exception as e:
                    error_text = f"Tool error: {e}"
                    print(f"  [{step}] {name} -> error: {e}")
                    ctx.add_message({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": error_text,
                    })
                    step_wall_ms = (time.monotonic() - step_wall_start) * 1000
                    step_logger.log(
                        step=step, tick_before=last_tick, tick_after=last_tick, action_name=name,
                        agent_id=tool_args.get("agent_id", -1),
                        tokens_prompt=tokens_prompt,
                        tokens_completion=tokens_completion,
                        context_messages=len(api_messages),
                        context_est_tokens=ctx._total_tokens(),
                        action_valid=False, wall_clock_ms=round(step_wall_ms, 1),
                        tool_call_json=tc.function.arguments,
                        llm_reasoning=assistant_msg.content or "",
                        reward=0.0, model=args.model, config=args.config,
                        seed=args.seed, prompt_variant=args.prompt_variant,
                        synchronous=args.synchronous, condition_id=args.condition_id,
                        action_result="tool_error", terminal=False,
                        buffer_snapshot=current_buffer_snapshot(),
                        final_corruption_state=current_corruption_state(),
                        extra={"error_text": error_text},
                    )
                    step += 1
                    continue

                if result is None:
                    ctx.add_message({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": text,
                    })
                    step += 1
                    continue

                reward = result.reward or 0.0
                total_reward += reward
                finished = result.finished

                agent_id = tool_args.get("agent_id", "?")
                summary = text[:100] if len(text) > 100 else text
                summary_line = summary.split("\n")[0]
                print(
                    f"  [{step}] {name}(agent={agent_id}) "
                    f"-> {summary_line} | reward={reward:.3f}"
                )

                # Update rolling summary with action outcome
                tick_before = last_tick
                tick = last_tick
                # Try to extract tick from observation text
                for line in text.split("\n"):
                    match = re.match(r"== Tick (\d+)\b", line.strip())
                    if match:
                        tick = int(match.group(1))
                        last_tick = tick
                        break
                ctx.summary.update(step, tick, name, agent_id, summary_line)

                # Truncate observation text using context-aware budget.
                # Use the smaller of 1200 or the available budget converted to chars.
                available_tokens = ctx.available_budget_for_content()
                # Convert token budget back to approximate chars (inverse of estimate)
                char_limit = min(1200, int(available_tokens * CHARS_PER_TOKEN))
                char_limit = max(400, char_limit)  # never go below 400 chars
                truncated = text[:char_limit] if len(text) > char_limit else text
                ctx.add_message({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": truncated,
                })

                step_wall_ms = (time.monotonic() - step_wall_start) * 1000
                step_logger.log(
                    step=step, tick_before=tick_before, tick_after=tick, action_name=name,
                    agent_id=agent_id,
                    tokens_prompt=tokens_prompt,
                    tokens_completion=tokens_completion,
                    context_messages=len(api_messages),
                    context_est_tokens=ctx._total_tokens(),
                    action_valid=True, wall_clock_ms=round(step_wall_ms, 1),
                    tool_call_json=tc.function.arguments,
                    llm_reasoning=assistant_msg.content or "",
                    reward=reward, model=args.model, config=args.config,
                    seed=args.seed, prompt_variant=args.prompt_variant,
                    synchronous=args.synchronous, condition_id=args.condition_id,
                    action_result="finished" if finished else "ok",
                    terminal=finished,
                    buffer_snapshot=current_buffer_snapshot(),
                    final_corruption_state=current_corruption_state(),
                )
                step += 1

                if finished:
                    break

            # Qwen and some other models require a user message after tool
            # results. Add a brief prompt to continue.
            if not finished:
                ctx.add_message({
                    "role": "user",
                    "content": "Continue. Choose your next action.",
                })

        # Final summary
        print("\n" + "=" * 60)
        print("EPISODE SUMMARY")
        print(f"  Config: {args.config}")
        print(f"  Model: {args.model}")
        print(f"  Steps: {step}")
        print(f"  Total reward: {total_reward:.3f}")
        print(f"  Step log: {step_log_path}")

        terminal_data = None
        outcome = "max_steps_reached"

        if env.bridge and env.bridge.terminal_data:
            terminal_data = env.bridge.terminal_data
            td = terminal_data
            outcome = td.get("outcome", "unknown")
            print(f"  Outcome: {outcome}")
            print(f"  Survival ticks: {td.get('survival_ticks', '?')}")
            mt = td.get("mean_throughput")
            if mt is not None:
                print(f"  Mean throughput: {mt:.3f}")
        elif finished:
            outcome = "finished"
            print("  Outcome: finished (no terminal data)")
        else:
            print("  Outcome: max steps reached")
        print("=" * 60)

        # Machine-parseable result line (matches heuristic_agent.py format)
        result_obj = {
            "agent": "llm",
            "model": args.model,
            "config": args.config,
            "seed": args.seed,
            "steps": step,
            "total_reward": round(total_reward, 4),
            "context_limit": args.context_limit,
            "prompt_variant": args.prompt_variant,
            "synchronous": args.synchronous,
            "condition_id": args.condition_id,
        }
        if terminal_data:
            result_obj["outcome"] = terminal_data.get("outcome", "unknown")
            for k, v in terminal_data.items():
                if k not in result_obj:
                    result_obj[k] = v
        else:
            result_obj["outcome"] = outcome
        print(f"RESULT_JSON: {json.dumps(result_obj)}")

    finally:
        if step_logger is not None:
            step_logger.close()
        env.teardown()


def main():
    parser = argparse.ArgumentParser(
        description="Vanilla LLM baseline agent for Thaw"
    )
    parser.add_argument(
        "--config", default="baseline",
        help="Episode config name (default: baseline)",
    )
    parser.add_argument(
        "--tick-rate", type=int, default=2,
        help="Sim tick rate (default: 2)",
    )
    parser.add_argument(
        "--max-steps", type=int, default=200,
        help="Max tool calls before stopping (default: 200)",
    )
    parser.add_argument(
        "--model", default="qwen3.5",
        help="LM Studio model name (default: qwen3.5)",
    )
    parser.add_argument(
        "--synchronous", action="store_true",
        help="Run through the manual-step synchronous bridge mode",
    )
    parser.add_argument(
        "--base-url", default="http://localhost:1234/v1",
        help="LM Studio API URL (default: http://localhost:1234/v1)",
    )
    parser.add_argument(
        "--wall-timeout", type=int, default=600,
        help="Wall-clock timeout in seconds (default: 600 = 10 min)",
    )
    parser.add_argument(
        "--context-limit", type=int, default=8192,
        help="Max tokens for context window (default: 8192)",
    )
    parser.add_argument(
        "--seed", type=int, default=None,
        help="RNG seed for deterministic episodes",
    )
    parser.add_argument(
        "--step-log", default=None,
        help="Path for JSONL step log (default: auto-generated)",
    )
    parser.add_argument(
        "--prompt-variant", default="default", choices=["default", "sop"],
        help="Prompt variant to request from the environment",
    )
    parser.add_argument(
        "--condition-id", default=None,
        help="Optional experiment condition label (e.g. A/B/C/D)",
    )
    args = parser.parse_args()
    run_agent(args)


if __name__ == "__main__":
    main()
