#!/usr/bin/env python3
"""Vanilla LLM baseline agent for Thaw. Uses local LM Studio (Qwen 3.5) for decisions."""

import argparse
import json
import sys
import time
from pathlib import Path

# Add project root to path so openreward imports work.
_project_root = str(Path(__file__).resolve().parents[2])
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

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
    }
    env = ThawEnvironment(task_spec=task_spec)

    print(f"Starting environment: config={args.config} tick_rate={args.tick_rate}")
    env.setup()

    try:
        # Get initial prompt
        prompt_blocks = env.get_prompt()
        initial_prompt = prompt_blocks[0].text

        system_msg = build_system_message(initial_prompt)
        messages = [{"role": "system", "content": system_msg}]

        # Initial user message
        messages.append({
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

        while step < args.max_steps and not finished:
            # Check wall-clock budget
            elapsed = time.monotonic() - wall_start
            if wall_budget and elapsed >= wall_budget:
                print(f"\n  Wall-clock budget reached ({wall_budget}s)")
                # Capture final state
                for aid in range(env._agent_count):
                    env.observe(ObserveParams(agent_id=aid))
                break
            # Trim conversation to avoid context overflow.
            # Keep system message + last N messages, but trim at safe
            # boundaries (never split a tool_call from its tool result).
            # With 4k context and large observations, 12 messages is about
            # the limit (system + 5-6 tool call/result pairs).
            max_history = 12
            if len(messages) > max_history + 1:
                tail = messages[-(max_history):]
                # Find the first safe trim point: skip any leading "tool"
                # role messages (orphaned results without their call).
                trim_start = 0
                while trim_start < len(tail) and tail[trim_start].get("role") == "tool":
                    trim_start += 1
                # Safety cap: don't trim away everything
                if trim_start >= len(tail):
                    trim_start = 0
                messages = [messages[0]] + tail[trim_start:]

            # Call LLM
            try:
                response = client.chat.completions.create(
                    model=args.model,
                    messages=messages,
                    tools=TOOLS,
                    tool_choice="auto",
                )
            except Exception as e:
                print(f"  LLM API error: {e}")
                time.sleep(1)
                continue

            choice = response.choices[0]
            assistant_msg = choice.message

            # If no tool call, re-prompt
            if not assistant_msg.tool_calls:
                text = assistant_msg.content or ""
                if text:
                    print(f"  [{step}] LLM thinking: {text[:120]}")
                messages.append({"role": "assistant", "content": text})
                messages.append({
                    "role": "user",
                    "content": "Please choose a tool to call.",
                })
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
            messages.append({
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
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": error_text,
                    })
                    step += 1
                    continue

                try:
                    result, text = dispatch_tool_call(env, name, tool_args)
                except Exception as e:
                    error_text = f"Tool error: {e}"
                    print(f"  [{step}] {name} -> error: {e}")
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": error_text,
                    })
                    step += 1
                    continue

                if result is None:
                    messages.append({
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

                # Truncate observation text to fit in context window.
                # Keep 1200 chars to preserve agent state, base status,
                # AND available_actions (needed for valid tool calls).
                truncated = text[:1200] if len(text) > 1200 else text
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": truncated,
                })
                step += 1

                if finished:
                    break

            # Qwen and some other models require a user message after tool
            # results. Add a brief prompt to continue.
            if not finished:
                messages.append({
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

        if env.bridge and env.bridge.terminal_data:
            td = env.bridge.terminal_data
            print(f"  Outcome: {td.get('outcome', 'unknown')}")
            print(f"  Survival ticks: {td.get('survival_ticks', '?')}")
            mt = td.get('mean_throughput')
            if mt is not None:
                print(f"  Mean throughput: {mt:.3f}")
        elif finished:
            print("  Outcome: finished (no terminal data)")
        else:
            print("  Outcome: max steps reached")
        print("=" * 60)

    finally:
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
        "--base-url", default="http://localhost:1234/v1",
        help="LM Studio API URL (default: http://localhost:1234/v1)",
    )
    parser.add_argument(
        "--wall-timeout", type=int, default=600,
        help="Wall-clock timeout in seconds (default: 600 = 10 min)",
    )
    args = parser.parse_args()
    run_agent(args)


if __name__ == "__main__":
    main()
