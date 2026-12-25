"""Check the tuning driver's config edits and gate without a viewer binary."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import tomllib
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.worlds import balance


def row(player: str, outcome: str = "loss", end: float = 40.0, **extra: object) -> dict:
    lanes = ("thermal", "power", "biofilter")
    return {
        "mission": "living_colony", "variant": "", "mode": "crew", "difficulty": "standard",
        "player": player, "outcome": outcome, "max_ticks": 2400, "end_tick": 2400,
        "reserve_end": dict.fromkeys(lanes, end), "reserve_max": dict.fromkeys(lanes, 100.0),
        "warnings": [], "objective_ticks": [400, 900, 2400],
        "trip_ticks": {"thermal": 250, "power": None, "biofilter": 200},
        "trips_broken_off": dict.fromkeys(lanes, 0),
        "longest_dead_stretch": {"ticks": 200, "from": 1, "to": 201},
        "longest_quiet_ticks": 600, "process_ticks": 40, "played": [[0, "wait", player]],
        "worth_doing_ticks": 1200, "commands": 12, "drained": 900, "falls": 1800,
    } | extra


GOOD = [row("idle", end=0), row("one-order", end=5), row("skip-idea", end=5),
        row("novice", end=20), row("competent", "win", 35), row("expert", "win", 60)]


class Configs(unittest.TestCase):
    def test_every_shipped_mission_survives_a_rewrite(self) -> None:
        for mission in balance.MISSIONS:
            data = tomllib.loads(balance.mission_file(mission).read_text("utf-8"))
            self.assertEqual(tomllib.loads(balance.dumps(data)), data, mission)

    def test_a_sweep_covers_the_grid_and_leaves_the_base_alone(self) -> None:
        base = tomllib.loads(balance.mission_file("first_supply").read_text("utf-8"))
        before = balance.dumps(base)
        rows = list(balance.variants(base, [
            balance.parse_set("outpost.*.drain_rate=0.01,0.02"),
            balance.parse_set("params.tick_compression=2"),
            balance.parse_set("scenario.success_criteria.0.quantity=3")]))
        self.assertEqual(balance.dumps(base), before)
        self.assertEqual(len(rows), 2)
        for rate, (_, config) in zip((0.01, 0.02), rows):
            for lane in ("thermal", "power", "biofilter"):
                self.assertEqual(config["outpost"][lane]["drain_rate"], rate)
            self.assertNotIn("drain_rate", config["outpost"]["position"])
            self.assertEqual(config["params"]["tick_compression"], 2)
            self.assertEqual(config["scenario"]["success_criteria"][0]["quantity"], 3)

    def test_a_path_that_matches_nothing_is_an_error(self) -> None:
        for path in ("outpots.thermal.drain_rate", "outpost.*.drian_rate", "resources.99.quality"):
            with self.subTest(path), self.assertRaises(ValueError):
                list(balance.variants({"outpost": {"thermal": {"drain_rate": 1}},
                                       "resources": []}, [(path, [1])]))
        for text in ("nothing", "=1", "a..b=1", "a=oops"):
            with self.subTest(text), self.assertRaises(argparse.ArgumentTypeError):
                balance.parse_set(text)

    def test_an_untouched_station_falls_before_the_shift_ends(self) -> None:
        for mission in ("first_supply", "night_shift", "one_more_reading"):
            path = balance.mission_file(mission)
            drained, falls = balance.untouched(path)
            self.assertLess(drained, falls)
            self.assertLess(falls, balance.load(path, "standard")["max_ticks"], mission)

    def test_a_difficulty_changes_only_the_settings_it_names(self) -> None:
        path = balance.mission_file("night_shift")
        standard, hard = balance.load(path, "standard"), balance.load(path, "hard")
        self.assertNotEqual(standard["outpost"]["power"], hard["outpost"]["power"])
        self.assertEqual(standard["outpost"]["thermal"]["buffer_max"],
                         hard["outpost"]["thermal"]["buffer_max"])
        self.assertEqual(standard["map"], hard["map"])

    def test_far_shore_snow_keeps_both_gates_and_the_full_shift(self) -> None:
        path = balance.mission_file("far_shore")
        hard = balance.load(path, "hard")
        self.assertEqual(hard["disasters"][:2], balance.load(path, "standard")["disasters"])
        shut, reopen = hard["disasters"][2:]
        self.assertEqual(shut["effect"]["route_id"], 4)
        self.assertEqual(shut["trigger"]["tick"] + reopen["trigger"]["delay"], 4400)
        for level, filters in (("calm", 8), ("standard", 12), ("hard", 12)):
            settings = balance.load(path, level)
            goals = settings["scenario"]["success_criteria"]
            self.assertEqual(goals[-2]["quantity"], filters)
            self.assertEqual(goals[-1], {"type": "survive_ticks", "ticks": settings["max_ticks"]})


class Gate(unittest.TestCase):
    def fails(self, rows: list[dict], difficulty: str = "standard") -> list[str]:
        return balance.gate(rows, difficulty)["fails"]

    def swap(self, player: str, **extra: object) -> list[dict]:
        return [r | extra if r["player"] == player else r for r in GOOD]

    def test_only_the_clean_challenge_expects_no_quarantine(self) -> None:
        clean = [r | {"mission": "station_receipts_681"} for r in GOOD]
        self.assertEqual(self.fails(clean), ["clean crew needs quarantine"])
        clean[2]["outcome"] = "win"
        self.assertEqual(self.fails(clean), [])
        for case in ("station_receipts_654", "station_receipts_693"):
            self.assertEqual(self.fails([r | {"mission": case} for r in clean]),
                             ["skip-idea wins"])

    def test_an_endurance_loss_counts_the_time_held_and_the_best_single_order(self) -> None:
        rows = [row(player, mission="long_watch_412", end_tick=tick)
                for player, tick in zip(balance.PLAYERS, [450, 650, 900, 1200, 1600, 710])]
        self.assertEqual(self.fails(rows), [])
        rows.append(row("line-heat", mission="long_watch_412", end_tick=1650))
        self.assertIn("one-order lasts as long as expert", self.fails(rows))
        rows[-1].update(player="competent", end_tick=2200)
        self.assertIn("skill doesn't show in survival time", self.fails(rows))

    def test_a_shift_needs_an_event_every_three_trips(self) -> None:
        dull = self.swap("competent", longest_quiet_ticks=751)
        self.assertEqual(self.fails(dull), ["no events"])
        self.assertEqual(self.fails(self.swap("competent", longest_quiet_ticks=750)), [])
        self.assertEqual(self.fails([r | {"mission": "first_supply"} for r in dull]), [])

    def test_decisions_are_reported_and_never_fail_the_gate(self) -> None:
        rows = self.swap("competent", choices={"longest_undecided": {"ticks": 2400}})
        judged = balance.gate(rows, "standard")
        self.assertEqual((judged["undecided"], judged["fails"]), (2400, []))

    def test_a_healthy_mission_passes_and_each_rule_can_fail(self) -> None:
        self.assertEqual(self.fails(GOOD), [])
        self.assertEqual(balance.gate(GOOD, "standard")["met"], 900)
        for player in ("idle", "one-order", "skip-idea"):
            self.assertEqual(self.fails(self.swap(player, outcome="win")), [f"{player} wins"])
        self.assertEqual(self.fails(self.swap("competent", outcome="loss")), ["competent loses"])
        self.assertEqual(self.fails(GOOD, "calm"), ["novice loses"])
        self.assertEqual(self.fails(self.swap("competent", outcome="loss"), "hard"), [])
        flat = [r | {"reserve_end": GOOD[0]["reserve_end"]} for r in GOOD]
        self.assertEqual(self.fails(flat), ["skill doesn't show"])
        queued = {"ticks": 290, "from": 1, "to": 291}
        self.assertEqual(self.fails(self.swap("competent", longest_dead_stretch=queued)), [])
        long = {"ticks": 291, "from": 1, "to": 292}
        self.assertEqual(self.fails(self.swap("competent", longest_dead_stretch=long)),
                         ["dead stretch"])

    def test_running_out_the_clock_is_not_a_loss_for_an_idle_player(self) -> None:
        self.assertEqual(self.fails(self.swap("idle", outcome="partial")),
                         ["idle runs out the clock"])

    def test_a_repeating_order_is_still_one_order(self) -> None:
        self.assertEqual(self.fails([*GOOD, row("line-heat", "win")]), ["one-order wins"])

    def test_the_basin_breathes_needs_both_of_its_own_plans_on_standard(self) -> None:
        rows = [r | {"mission": "basin_breathes"} for r in GOOD]
        for outcome, fails in (("win", []), ("loss", ["one plan"])):
            other = rows[4] | {"player": "three-divers", "outcome": outcome,
                               "played": [[9, "move", {}]]}
            both = [*rows, other]
            self.assertEqual(self.fails(both), fails)
        self.assertIn("three-divers", balance.players_for("basin_breathes", "standard"))
        self.assertNotIn("three-divers", balance.players_for("basin_breathes", "hard"))

    def test_only_the_unaffected_control_can_ignore_bad_receipts(self) -> None:
        players = balance.players_for("conflicting_reports", "hard")
        for player in ("take-loads", "first-warning"):
            self.assertIn(player, players)
        for schedule in balance.REPORTS:
            rows = [r | {"mission": "conflicting_reports", "schedule": schedule}
                    for r in self.swap("skip-idea", outcome="win")]
            expected = [] if schedule == "unaffected" else ["skip-idea wins"]
            self.assertEqual(self.fails(rows), expected)
            self.assertIn("first warning wins", self.fails(
                [*rows, rows[4] | {"player": "first-warning"}]))
            self.assertIn("one plan", self.fails([*rows, rows[0] | {"player": "take-loads"}]))

    def test_cut_road_needs_both_the_field_station_and_the_dry_spells(self) -> None:
        rows = [r | {"mission": "cut_road"} for r in GOOD]
        for level in ("calm", "standard", "hard"):
            suffix = "-quick" if level == "hard" else ""
            dry, bench = "dry-spells" + suffix, "field-bench" + suffix
            players = balance.players_for("cut_road", level)
            self.assertIn(dry, players)
            self.assertIn(bench, players)
            haul = rows[4] | {"player": dry}
            build = rows[4] | {"player": bench, "played": [[9, "build", {}]]}
            self.assertNotIn("one plan", self.fails([*rows, haul, build], level))
            for lost in (haul, build):
                other = build if lost is haul else haul
                self.assertIn("one plan", self.fails([*rows, other, lost | {"outcome": "loss"}], level))

    def test_night_shift_needs_a_close_call_and_two_plans(self) -> None:
        low = [{"lane": "power", "status": "low", "tick": 900}]
        rows = [r | {"mission": "night_shift"} for r in self.swap("competent", warnings=low)]
        both = [*rows, rows[4] | {"player": "full-packs", "played": [[9, "move", {}]]}]
        self.assertEqual(self.fails(both), [])
        self.assertEqual(self.fails([*rows, rows[0] | {"player": "full-packs"}]), ["one plan"])
        calm = [r | {"warnings": []} for r in both]
        self.assertEqual(self.fails(calm), ["reserves never run low"])
        # Hard asks for two plans at the expert's skill.
        self.assertEqual(self.fails([*rows, rows[0] | {"player": "short-trips"}], "hard"),
                         ["one plan"])

    def test_two_plans_that_play_out_the_same_are_one(self) -> None:
        low = [{"lane": "power", "status": "low", "tick": 900}]
        rows = [r | {"mission": "night_shift", "seed": 1}
                for r in self.swap("competent", warnings=low)]
        twin = [*rows, rows[4] | {"player": "full-packs"}]
        self.assertEqual(self.fails(twin), ["one plan"])
        self.assertEqual(balance.gate(twin, "standard")["plans"], ["competent"])

    def test_plans_that_differ_on_a_few_seeds_are_still_one(self) -> None:
        def three(player: str, changed: int) -> list[dict]:
            return [row(player, "win", seed=seed, played=[
                [100, "standing_order", {"lane": "power"}, [seed, len(player)]],
                [900 + (seed < changed), "move", {}]]) for seed in range(3)]

        mine = three("competent", 0)
        self.assertEqual(balance.distinct([*mine, *three("full-packs", 1)],
                                          ("competent", "full-packs")), ["competent"])
        self.assertEqual(balance.distinct([*mine, *three("full-packs", 2)],
                                          ("competent", "full-packs")), ["competent", "full-packs"])

    def test_the_verdict_counts_and_names_the_failures(self) -> None:
        good = balance.gate(GOOD, "standard")
        bad = balance.gate(self.swap("idle", outcome="win"), "standard")
        key = ("living_colony", "", "crew", "standard")
        self.assertEqual(balance.verdict([(key, GOOD, good)], "1,2,3"),
                         "GATE PASSED: all 1 rows, seeds 1 to 3 (3)")
        line = balance.verdict([(key, GOOD, good), (key, GOOD, bad)], "7")
        self.assertEqual(line, "GATE FAILED: 1 of 2 rows, seed 7: "
                               "living_colony crew standard (idle wins)")
        self.assertIn("not every rule", balance.verdict([(key, GOOD, good)], "7", partial=True))

    def test_hard_on_a_mission_without_it_is_an_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "untuned.toml"
            path.write_text("max_ticks = 300", encoding="utf-8")
            self.assertIsNone(balance.load(path, "hard"))
            with self.assertRaisesRegex(SystemExit, "no mission here has a Hard version"):
                balance.main(["--mission", "far_shore", "--config", str(path),
                              "--difficulty", "hard"])

    def test_the_first_mission_may_be_won_without_its_idea(self) -> None:
        rows = [r | {"mission": "first_supply"} for r in self.swap("skip-idea", outcome="win")]
        self.assertEqual(self.fails(rows), [])

    def test_the_longest_trip_is_the_slowest_reserve_at_its_quickest(self) -> None:
        def trips(player: str, heat: int | None, power: int | None, broken: int = 0) -> dict:
            return row(player, trip_ticks={"thermal": heat, "power": power},
                       trips_broken_off={"thermal": broken, "power": 0})

        self.assertEqual(balance.supply_trip(
            [trips("competent", 980, 333, 1), trips("competent", 954, 340)]), 954)
        others = [trips("line-heat", 990, 333), trips("line-heat", 954, 333),
                  trips("twos-heat", 668, 333), trips("novice", 2000, 333)]
        # Every heat trip was broken off, so a repeating heat order stands in.
        self.assertEqual(balance.supply_trip([trips("competent", None, 333, 2), *others]), 954)
        # Nobody has to wait for heat the competent player never fetches.
        self.assertEqual(balance.supply_trip([trips("competent", None, 333), *others]), 333)
        self.assertIsNone(balance.supply_trip([trips("competent", None, None)]))


class Run(unittest.TestCase):
    def test_a_sweep_runs_the_binary_and_reports_each_variant(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            fake, out = Path(folder) / "viewer", Path(folder) / "rows.json"
            fake.write_text(f"""#!{sys.executable}
import json, sys, tomllib
flags = dict(zip(sys.argv[2::2], sys.argv[3::2]))
rate = tomllib.load(open(flags["--config"], "rb"))["outpost"]["power"]["drain_rate"]
rows = json.loads({json.dumps(json.dumps(GOOD))})
if "--choices" in flags:
    rows = [r for r in rows if r["player"] == flags["--players"]]
for r in rows:
    r["mission"], r["seed"] = flags["--mission"], 1
    if "--choices" in flags:
        r["choices"] = {{"longest_undecided": {{"ticks": 300}}}}
    if rate < 0.01:
        r["outcome"] = "win"
json.dump(rows, open(flags["--out"], "w"))
""", encoding="utf-8")
            fake.chmod(0o755)
            text = io.StringIO()
            argv = ["--binary", str(fake), "--mission", "living_colony", "--json-out", str(out),
                    "--set", "outpost.*.drain_rate=0.001,0.05", "--decisions"]
            with contextlib.redirect_stdout(text):
                self.assertEqual(balance.main(argv), 1)
                self.assertEqual(balance.main([*argv[:-2], "outpost.*.drain_rate=0.05"]), 0)
            lines = text.getvalue().splitlines()
            self.assertTrue(lines[5].startswith("GATE FAILED: 1 of 2 rows"), lines[5])
            self.assertTrue(lines[-1].startswith("GATE PASSED"), lines[-1])
            self.assertIn("idle wins", lines[2])
            self.assertTrue(lines[3].endswith("| pass |"), lines[3])
            self.assertEqual(len(json.loads(out.read_text("utf-8"))), 6)


if __name__ == "__main__":
    unittest.main()
