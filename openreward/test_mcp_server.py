"""Exercise the public MCP tools over their actual stdio transport."""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

import pytest
from mcp import Client
from mcp.client.stdio import StdioServerParameters

from openreward import sim_manager


ROOT = Path(__file__).resolve().parents[1]


def _binary():
    try:
        return sim_manager._find_thaw_sim_binary()
    except FileNotFoundError:
        return None


@pytest.fixture
def short_episode():
    import toml
    from uuid import uuid4

    config = toml.load(ROOT / "episodes/level0_12x.toml")
    config["max_ticks"] = 3
    path = ROOT / "episodes" / f"zz_test_mcp_short_{uuid4().hex}.toml"
    path.write_text(toml.dumps(config))
    try:
        yield path.stem
    finally:
        path.unlink(missing_ok=True)


@pytest.mark.skipif(_binary() is None, reason="thaw-sim binary not built")
def test_stdio_tools_play_episode_with_filtered_exact_tick_views(short_episode):
    async def run():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "openreward.mcp_server"],
            cwd=ROOT,
            env={"THAW_SIM_BINARY": _binary(), "PYTHONPATH": str(ROOT),
                 "PATH": os.environ.get("PATH", "")},
        )
        async with Client(params) as client:
            names = {tool.name for tool in (await client.list_tools()).tools}
            assert names == {"reset_episode", "step_episode", "observe_seat",
                             "list_offered_actions", "step_offered_actions",
                             "save_episode", "restore_episode", "close_episode"}

            async def call(name, arguments=None):
                result = await client.call_tool(name, arguments or {})
                assert not result.is_error, result.content
                return result.structured_content

            turn = await call("reset_episode", {"config": "fog_r60_1x", "seed": 7})
            assert turn["tick"] == 1 and turn["seats"] == [0, 1]
            for seat in turn["seats"]:
                view = await call("observe_seat", {"seat": seat})
                assert set(view) == {"tick", "seat", "observation"}
                assert view["tick"] == view["observation"]["tick"] == 1
                assert view["observation"]["visible_resources"] == []
                assert "global_state" not in view["observation"]
                assert "nodes" not in view["observation"]

            incomplete = await client.call_tool("step_episode", {
                "commands": {"0": "Noop"}})
            assert incomplete.is_error
            assert (await call("observe_seat", {"seat": 0}))["tick"] == 1
            turn = await call("step_episode", {"commands": {
                "0": {"Move": {"target": {"x": -120.0, "y": 60.0}}},
                "1": "Noop",
            }})
            assert turn["tick"] == 2
            assert "observations" not in turn
            views = [await call("observe_seat", {"seat": seat}) for seat in (0, 1)]
            assert {view["observation"]["last_action_outcome"]["outcome_tick"]
                    for view in views} == {2}
            assert views[0]["observation"]["last_action_outcome"]["action_submitted"]["action_type"] == "move"
            assert views[1]["observation"]["last_action_outcome"]["action_submitted"]["action_type"] == "noop"

            saved = await call("save_episode")
            assert set(saved) == {"handle", "tick"} and saved["tick"] == 2
            handle = saved["handle"]
            assert isinstance(handle, str) and len(handle) >= 20
            noops = {"0": "Noop", "1": "Noop"}
            first = await call("step_episode", {"commands": noops})
            first_views = [await call("observe_seat", {"seat": seat}) for seat in (0, 1)]
            restored = await call("restore_episode", {"handle": handle})
            assert restored["tick"] == 2 and not restored["terminated"]
            assert "observations" not in restored and "snapshot" not in restored
            unread = await client.call_tool("step_episode", {"commands": noops})
            assert unread.is_error
            assert (await call("observe_seat", {"seat": 0})) == views[0]
            unread = await client.call_tool("step_episode", {"commands": noops})
            assert unread.is_error
            assert (await call("observe_seat", {"seat": 1})) == views[1]
            replay = await call("step_episode", {"commands": noops})
            assert replay == first
            assert [await call("observe_seat", {"seat": seat}) for seat in (0, 1)] == first_views
            await call("restore_episode", {"handle": handle})
            assert [await call("observe_seat", {"seat": seat}) for seat in (0, 1)] == views
            private_text = "discarded MCP branch note"
            divergent = await call("step_episode", {"commands": {
                "0": "Noop", "1": {"SendMessage": {
                    "message": {"sender": 1, "tick": 2,
                                "payload": {"Note": {"text": private_text}}},
                    "target": {"Agent": 0},
                }},
            }})
            assert divergent["tick"] == first["tick"]
            recipient = await call("observe_seat", {"seat": 0})
            sender = await call("observe_seat", {"seat": 1})
            assert recipient != first_views[0]
            assert any(private_text in str(message)
                       for message in recipient["observation"]["messages"])
            assert all(private_text not in str(message)
                       for message in sender["observation"]["messages"])
            assert "global_state" not in recipient["observation"]
            assert "nodes" not in recipient["observation"]

            await call("restore_episode", {"handle": handle})
            restored_views = [await call("observe_seat", {"seat": seat})
                              for seat in (0, 1)]
            assert all(private_text not in str(message)
                       for view in restored_views
                       for message in view["observation"]["messages"])
            for _ in range(7):
                another = await call("save_episode")
                assert another["tick"] == 2
            full = await client.call_tool("save_episode", {})
            assert full.is_error

            turn = await call("reset_episode", {"config": str(short_episode), "seed": 9})
            stale = await client.call_tool("restore_episode", {"handle": handle})
            assert stale.is_error
            terminal_handle = (await call("save_episode"))["handle"]
            first_after_save = await call("step_episode", {"commands": {
                str(seat): "Noop" for seat in turn["seats"]}})
            first_after_save_views = [await call("observe_seat", {"seat": seat})
                                      for seat in turn["seats"]]
            turn = first_after_save
            for _ in range(3):
                if turn["terminated"]:
                    break
                turn = await call("step_episode", {"commands": {
                    str(seat): "Noop" for seat in turn["seats"]}})
            assert turn["terminated"] and turn["tick"] == turn["result"]["survival_ticks"]
            assert turn["result"]["outcome"] in {"win", "loss"}
            for seat in turn["seats"]:
                view = await call("observe_seat", {"seat": seat})
                assert view["tick"] == turn["tick"]
            restored = await call("restore_episode", {"handle": terminal_handle})
            assert restored["tick"] == 1 and not restored["terminated"]
            assert restored["result"] is None
            assert [await call("observe_seat", {"seat": seat})
                    for seat in restored["seats"]]
            replay = await call("step_episode", {"commands": {
                str(seat): "Noop" for seat in restored["seats"]}})
            assert replay == first_after_save
            assert [await call("observe_seat", {"seat": seat})
                    for seat in restored["seats"]] == first_after_save_views
            assert (await call("close_episode")) == {"closed": True}
            closed = await client.call_tool("observe_seat", {"seat": 0})
            assert closed.is_error
            closed_handle = await client.call_tool("restore_episode", {
                "handle": terminal_handle})
            assert closed_handle.is_error

    asyncio.run(run())


@pytest.mark.skipif(_binary() is None, reason="thaw-sim binary not built")
def test_stdio_client_plays_only_filtered_offered_actions(short_episode):
    async def run():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "openreward.mcp_server"],
            cwd=ROOT,
            env={"THAW_SIM_BINARY": _binary(), "PYTHONPATH": str(ROOT),
                 "PATH": os.environ.get("PATH", "")},
        )
        async with Client(params) as client:
            async def call(name, arguments=None):
                result = await client.call_tool(name, arguments or {})
                assert not result.is_error, result.content
                return result.structured_content

            await call("reset_episode", {"config": "fog_r60_1x", "seed": 7})
            offers = [await call("list_offered_actions", {"seat": seat})
                      for seat in (0, 1)]
            assert all(offer["tick"] == 1 for offer in offers)
            assert all("global_state" not in str(offer) for offer in offers)
            assert all(not any(row["kind"] == "Gather" for row in offer["actions"])
                       for offer in offers)

            def choose(offer, kind):
                return next(row for row in offer["actions"] if row["kind"] == kind)

            move = choose(offers[0], "Move")
            noop = choose(offers[1], "Noop")
            invalid = await client.call_tool("step_offered_actions", {
                "choices": {"0": "missing-choice", "1": noop["choice_id"]},
            })
            assert invalid.is_error
            assert (await call("observe_seat", {"seat": 0}))["tick"] == 1
            cross_seat = await client.call_tool("step_offered_actions", {
                "choices": {"0": move["choice_id"],
                            "1": choose(offers[0], "Noop")["choice_id"]},
            })
            assert cross_seat.is_error
            assert (await call("observe_seat", {"seat": 0}))["tick"] == 1
            turn = await call("step_offered_actions", {
                "choices": {"0": move["choice_id"], "1": noop["choice_id"]},
            })
            assert turn["tick"] == 2 and not turn["terminated"]
            view = await call("observe_seat", {"seat": 0})
            assert view["observation"]["last_action_outcome"]["action_submitted"][
                "action_type"] == "move"
            assert "global_state" not in view["observation"]
            assert "nodes" not in view["observation"]
            stale = await client.call_tool("step_offered_actions", {
                "choices": {"0": move["choice_id"], "1": noop["choice_id"]},
            })
            assert stale.is_error
            assert (await call("observe_seat", {"seat": 0}))["tick"] == 2

            saved = await call("save_episode")
            current = [await call("list_offered_actions", {"seat": seat})
                       for seat in (0, 1)]
            continue_move = choose(current[0], "Continue")
            turn = await call("step_offered_actions", {
                "choices": {"0": continue_move["choice_id"],
                            "1": choose(current[1], "Noop")["choice_id"]},
            })
            assert turn["tick"] == 3
            advanced_views = [await call("observe_seat", {"seat": seat})
                              for seat in (0, 1)]
            assert advanced_views[0]["observation"]["last_action_outcome"][
                "action_submitted"]["action_type"] == "move"

            await call("restore_episode", {"handle": saved["handle"]})
            unread = await client.call_tool("step_offered_actions", {
                "choices": {"0": continue_move["choice_id"],
                            "1": choose(current[1], "Noop")["choice_id"]},
            })
            assert unread.is_error
            assert (await call("observe_seat", {"seat": 0}))["tick"] == 2
            assert (await call("observe_seat", {"seat": 1}))["tick"] == 2
            stale_after_restore = await client.call_tool("step_offered_actions", {
                "choices": {"0": continue_move["choice_id"],
                            "1": choose(current[1], "Noop")["choice_id"]},
            })
            assert stale_after_restore.is_error
            assert (await call("observe_seat", {"seat": 0}))["tick"] == 2
            fresh = [await call("list_offered_actions", {"seat": seat})
                     for seat in (0, 1)]
            replay = await call("step_offered_actions", {
                "choices": {"0": choose(fresh[0], "Continue")["choice_id"],
                            "1": choose(fresh[1], "Noop")["choice_id"]},
            })
            assert replay == turn
            assert [await call("observe_seat", {"seat": seat})
                    for seat in (0, 1)] == advanced_views

            turn = await call("reset_episode", {"config": str(short_episode), "seed": 9})
            for _ in range(3):
                if turn["terminated"]:
                    break
                offers = [await call("list_offered_actions", {"seat": seat})
                          for seat in turn["seats"]]
                turn = await call("step_offered_actions", {
                    "choices": {str(offer["seat"]): choose(offer, "Noop")["choice_id"]
                                for offer in offers},
                })
            assert turn["terminated"] and turn["tick"] == turn["result"]["survival_ticks"]
            assert turn["result"]["outcome"] in {"win", "loss"}
            for seat in turn["seats"]:
                assert (await call("observe_seat", {"seat": seat}))["tick"] == turn["tick"]
            await call("close_episode")

    asyncio.run(run())


@pytest.mark.skipif(_binary() is None, reason="thaw-sim binary not built")
def test_stdio_offered_actions_can_use_an_episode_control():
    async def run():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "openreward.mcp_server"],
            cwd=ROOT,
            env={"THAW_SIM_BINARY": _binary(), "PYTHONPATH": str(ROOT),
                 "THAW_SIM_EXTRA_ARGS": "--lua-mod thaw-sim/content/lua_control_thaw.lua",
                 "PATH": os.environ.get("PATH", "")},
        )
        async with Client(params) as client:
            async def call(name, arguments=None):
                result = await client.call_tool(name, arguments or {})
                assert not result.is_error, result.content
                return result.structured_content

            await call("reset_episode", {"config": "operate_ice_gate_dev", "seed": 7})
            offers = await call("list_offered_actions", {"seat": 0})
            interact = next(row for row in offers["actions"]
                            if row["kind"] == "Interact")
            assert interact["action"] == {"Interact": {"interaction_id": 1}}
            turn = await call("step_offered_actions", {
                "choices": {"0": interact["choice_id"]},
            })
            assert turn["tick"] == 2
            view = await call("observe_seat", {"seat": 0})
            assert view["observation"]["visible_routes"][0]["traversable"]
            assert view["observation"]["last_action_outcome"][
                "action_submitted"]["action_type"] == "interact"
            await call("close_episode")

    asyncio.run(run())
