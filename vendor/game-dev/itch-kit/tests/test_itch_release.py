"""Offline tests for itch_release.py and butler_guard.py.

Every run goes against a fake itch API on loopback and a fake butler that
records its argv, environment names and -i file. Each refusal of checks 1 to 9
is pinned, and every run asserts that no key appears in stdout, stderr or any
butler argv.

    python3 -m unittest discover -s capabilities/itch-kit/tests
"""

from __future__ import annotations

import contextlib
import gzip
import hashlib
import io
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / "fixtures"))
sys.path.insert(0, str(KIT))

import butler_guard  # noqa: E402
import itch_release  # noqa: E402
from fake_itch import (FORBIDDEN, PEN, PEN_KEY, PEN_USER, REAL, REAL_KEY, REAL_USER, SCOPED_KEY,  # noqa: E402
                       World, make_zip, write_secret, zip_bytes)

KEYS = (PEN_KEY, REAL_KEY, SCOPED_KEY)


def sha(text: str | bytes) -> str:
    return hashlib.sha256(text.encode() if isinstance(text, str) else text).hexdigest()


def install_guard(source: str, real: Path | str, itch: Path | str) -> str:
    """butler_guard.py as tools/install_itch.py writes it."""
    for line in ("REAL_BUTLER: str | None = None", "ITCH_DIR: str | None = None"):
        assert source.count(line) == 1, line
    source = source.replace("REAL_BUTLER: str | None = None", f"REAL_BUTLER: str | None = {str(real)!r}")
    return source.replace("ITCH_DIR: str | None = None", f"ITCH_DIR: str | None = {str(itch)!r}")


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.world = World(Path(self.tmp.name)).__enter__()

    def tearDown(self) -> None:
        self.world.__exit__(None, None, None)
        self.tmp.cleanup()

    def run_tool(self, *args: str, stdin: str = "", env: dict[str, str] | None = None,
                 butler: bool = False) -> subprocess.CompletedProcess:
        done = self.world.run(*args, stdin=stdin, env=env, butler=butler)
        self.assert_no_leak(done)
        return done

    def assert_no_leak(self, done: subprocess.CompletedProcess | str) -> None:
        texts = [done] if isinstance(done, str) else [done.stdout, done.stderr]
        for key in KEYS:
            for text in texts:
                self.assertNotIn(key, text)
            for call in self.world.calls():
                self.assertFalse(any(key in word for word in call["argv"]), call["argv"])

    def run_tty(self, *args: str, answer: str | None, env: dict[str, str] | None = None,
                on_prompt=None) -> tuple[int, str]:  # type: ignore[no-untyped-def]
        code, output = self.world.run_tty(*args, answer=answer, env=env, on_prompt=on_prompt)
        self.assert_no_leak(output)
        return code, output

    def assert_work_dir_removed(self) -> None:
        self.assertEqual([], list(self.world.tmpdir.iterdir()))

    def refused(self, done: subprocess.CompletedProcess, step: int, *phrases: str) -> None:
        self.assertEqual(1, done.returncode, done.stdout + done.stderr)
        self.assertIn(f"refused at check {step} ({itch_release.CHECKS[step]})", done.stderr)
        for phrase in phrases:
            self.assertIn(phrase, done.stderr)

    def commands(self) -> list[str]:
        return [call["command"] for call in self.world.calls()]

    def pushes(self) -> list[dict]:
        return [call for call in self.world.calls() if call["command"] == "push"]


class PreflightLocal(Base):
    def test_preflight_passes_and_only_probes(self) -> None:
        done = self.run_tool("preflight")
        self.assertEqual(0, done.returncode, done.stderr)
        for step in range(1, 9):
            self.assertIn(f"check {step} ", done.stdout)
        self.assertIn("account  penname", done.stdout)
        self.assertIn("channel  html5: dist/pen-game-1.2.3-html5.zip", done.stdout)
        self.assertEqual(["status"], self.commands())
        call = self.world.calls()[0]
        # butler gets a private 0600 copy of the checked key, never the persona's key file itself.
        self.assertEqual("-i", call["argv"][0])
        self.assertEqual(["status", f"{PEN_USER}/pen-game"], call["argv"][2:])
        self.assertTrue(Path(call["identity"]).is_relative_to(self.world.tmpdir))
        self.assertEqual(0o600, call["identity_mode"])
        self.assertEqual(sha(PEN_KEY), call["identity_sha256"])
        self.assertFalse(call["env_has_key"])
        self.assertEqual({"Bearer " + PEN_KEY}, {r.authorization for r in self.world.api.requests})
        self.assert_work_dir_removed()

    def test_check1_missing_config(self) -> None:
        (self.world.game / "release" / "itch-publish.toml").unlink()
        self.refused(self.run_tool("preflight"), 1, "no config")

    def test_check1_bad_schema(self) -> None:
        path = self.world.game / "release" / "itch-publish.toml"
        path.write_text(path.read_text().replace("schema = 1", "schema = 2"))
        self.refused(self.run_tool("preflight"), 1, "schema must be 1")

    def test_check1_bad_target(self) -> None:
        self.world.write_config(target="penname")
        self.refused(self.run_tool("preflight"), 1, "USER/GAME")

    def test_check1_no_registry(self) -> None:
        (self.world.itch / "personas.toml").unlink()
        self.refused(self.run_tool("preflight"), 1, "no persona registry")

    def test_check1_persona_not_in_registry(self) -> None:
        self.world.write_config(persona="ghost")
        self.refused(self.run_tool("preflight"), 1, "persona 'ghost' is not in")
        self.assertEqual([], self.world.api.requests)

    def test_check1_target_copied_from_the_other_persona(self) -> None:
        self.world.write_config(target=f"{REAL_USER}/real-game")
        self.refused(self.run_tool("preflight"), 1, f"belongs to {REAL_USER}", f"is itch user {PEN_USER}")
        self.assertEqual([], self.world.api.requests)

    def test_check2_env_key_set(self) -> None:
        done = self.run_tool("preflight", env=self.world.env(BUTLER_API_KEY=REAL_KEY))
        self.refused(done, 2, "BUTLER_API_KEY is set")
        self.assertEqual([], self.world.api.requests)
        self.assertEqual([], self.world.calls())

    def test_check2_env_key_set_but_empty(self) -> None:
        self.refused(self.run_tool("preflight", env=self.world.env(BUTLER_API_KEY="")), 2)

    def test_check3_missing_key_file(self) -> None:
        (self.world.personas / f"{PEN}.key").unlink()
        self.refused(self.run_tool("preflight"), 3, "does not exist")

    def test_check3_mode_not_0600(self) -> None:
        (self.world.personas / f"{PEN}.key").chmod(0o644)
        self.refused(self.run_tool("preflight"), 3, "mode 0644, not 0600")
        self.assertEqual([], self.world.api.requests)

    def test_check3_outside_personas(self) -> None:
        write_secret(self.world.itch / "loose.key", PEN_KEY)
        self.world.registry[PEN]["key_file"] = "loose.key"
        self.world.write_registry()
        self.refused(self.run_tool("preflight"), 3, "is not under")

    def test_check3_resolves_to_butler_creds(self) -> None:
        creds = self.world.itch / "butler_creds"
        write_secret(creds, PEN_KEY)
        link = self.world.personas / f"{PEN}.key"
        link.unlink()
        link.symlink_to(creds)
        self.refused(self.run_tool("preflight"), 3, "butler_creds")
        self.assertEqual([], self.world.api.requests)

    def test_check3_butler_creds_exists(self) -> None:
        write_secret(self.world.itch / "butler_creds", PEN_KEY)
        self.refused(self.run_tool("preflight"), 3, "butler_creds exists", "mv ")
        self.assertEqual([], self.world.api.requests)

    def test_check3_itch_dir_open_to_others(self) -> None:
        self.world.itch.chmod(0o755)
        self.refused(self.run_tool("preflight"), 3, "mode 0755", "chmod 700")
        self.assertEqual([], self.world.api.requests)

    def test_check3_personas_dir_open_to_the_group(self) -> None:
        self.world.personas.chmod(0o750)
        self.refused(self.run_tool("preflight"), 3, "mode 0750")

    def test_check3_owner(self) -> None:
        with mock.patch.object(itch_release.os, "getuid", return_value=os.getuid() + 1):
            with self.assertRaises(itch_release.Refusal) as caught:
                itch_release.check_key_file(self.world.personas / f"{PEN}.key", self.world.itch)
        self.assertIn("not owned by you", caught.exception.message)

    def test_check3_not_a_key(self) -> None:
        write_secret(self.world.personas / f"{PEN}.key", "two words\n")
        self.refused(self.run_tool("preflight"), 3, "does not hold an itch API key")

    def test_check4_key_belongs_to_the_other_account(self) -> None:
        write_secret(self.world.personas / f"{PEN}.key", REAL_KEY)
        self.refused(self.run_tool("preflight"), 4, f"belongs to itch user {REAL_USER}, not {PEN_USER}")
        self.assertEqual([], self.world.calls())

    def test_check4_scoped_key(self) -> None:
        write_secret(self.world.personas / f"{PEN}.key", SCOPED_KEY)
        self.refused(self.run_tool("preflight"), 4, "HTTP 403", "persona add")

    def test_check4_revoked_key(self) -> None:
        write_secret(self.world.personas / f"{PEN}.key", "revokedKEY0000000000")
        self.refused(self.run_tool("preflight"), 4, "HTTP 401", "persona add")

    def test_check4_redirect_is_not_followed(self) -> None:
        self.world.api.redirect = True
        self.refused(self.run_tool("preflight"), 4, "HTTP 302")
        self.assertEqual(["/profile"], [r.path for r in self.world.api.requests])

    def test_check4_names_compared_without_case(self) -> None:
        self.world.api.users[PEN_KEY] = "PenName"
        self.world.api.games["PenName"] = ["https://PenName.itch.io/Pen-Game/"]
        self.assertEqual(0, self.run_tool("preflight").returncode)

    def test_check5_game_not_in_the_account(self) -> None:
        self.world.write_config(target=f"{PEN_USER}/pen-gmae")
        self.refused(self.run_tool("preflight"), 5, f"https://{PEN_USER}.itch.io/pen-gmae")
        self.assertEqual([], self.world.calls())

    def test_check5_uses_the_host_the_api_gives(self) -> None:
        # An underscore in a username becomes a hyphen in the account's itch.io address.
        self.world.registry[PEN]["itch_user"] = "pen_name"
        self.world.write_registry()
        self.world.write_config(target="pen_name/pen-game")
        self.world.api.users[PEN_KEY] = "pen_name"
        self.world.api.hosts["pen_name"] = "pen-name.itch.io"
        self.world.api.games["pen_name"] = ["https://pen-name.itch.io/pen-game"]
        done = self.run_tool("preflight")
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertIn("check 5 game: https://pen-name.itch.io/pen-game is one of", done.stdout)

    def test_check5_custom_domain_only_when_listed(self) -> None:
        self.world.api.games[PEN_USER] = ["https://games.example.com/pen-game/"]
        self.refused(self.run_tool("preflight"), 5, f"https://{PEN_USER}.itch.io/pen-game")
        self.world.write_config(extra='domains = ["games.example.com"]')
        done = self.run_tool("preflight")
        self.assertEqual(0, done.returncode, done.stderr)
        self.world.write_config(extra='domains = ["other.example.com"]')
        self.refused(self.run_tool("preflight"), 5, "https://other.example.com/pen-game")

    def test_check5_same_slug_on_another_host(self) -> None:
        self.world.api.games[PEN_USER] = [f"https://{REAL_USER}.itch.io/pen-game"]
        self.refused(self.run_tool("preflight"), 5)

    def test_check1_bad_domains(self) -> None:
        self.world.write_config(extra='domains = "games.example.com"')
        self.refused(self.run_tool("preflight"), 1, "domains must be a list")

    def test_check6_glob_matches_nothing(self) -> None:
        self.world.write_config(channels={"html5": "dist/missing-*.zip"})
        self.refused(self.run_tool("preflight"), 6, "matches 0 files")

    def test_check6_glob_matches_two(self) -> None:
        make_zip(self.world.game / "dist" / "pen-game-1.2.2-html5.zip", {"index.html": "old"})
        self.refused(self.run_tool("preflight"), 6, "matches 2 files")

    def test_check6_glob_outside_the_root(self) -> None:
        self.world.write_config(channels={"html5": "../*.zip"})
        self.refused(self.run_tool("preflight"), 6, "without ..")

    def test_check6_version_key_missing(self) -> None:
        self.world.write_config(version='{ file = "release.json", key = "release" }')
        self.refused(self.run_tool("preflight"), 6, "has no 'release'")

    def test_check6_version_empty(self) -> None:
        (self.world.game / "release.json").write_text(json.dumps({"version": "  "}))
        self.refused(self.run_tool("preflight"), 6, "empty")

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.world.game), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                        "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args],
                       check=True, capture_output=True)

    def test_check6_version_from_git_tag(self) -> None:
        self.git("init", "-q")
        self.git("commit", "-q", "--allow-empty", "-m", "start")
        self.world.write_config(version='{ from = "git-tag", strip_prefix = "viewer-" }')
        self.refused(self.run_tool("preflight"), 6, "0 tags starting 'viewer-'")
        self.git("tag", "viewer-")
        self.refused(self.run_tool("preflight"), 6, "empty")
        self.git("tag", "-d", "viewer-")
        self.git("tag", "viewer-2.0.1")
        done = self.run_tool("preflight")
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertIn("version 2.0.1", done.stdout)

    def leak(self, members: dict[str, str | bytes]) -> subprocess.CompletedProcess:
        (self.world.game / "dist" / "pen-game-1.2.3-html5.zip").unlink()
        make_zip(self.world.game / "dist" / "pen-game-1.2.3-html5.zip", members)
        done = self.run_tool("preflight")
        self.assertNotIn(FORBIDDEN.casefold(), (done.stdout + done.stderr).casefold())
        self.assertEqual([], self.world.calls())
        return done

    def test_check7_forbidden_text(self) -> None:
        done = self.leak({"index.html": "<p>made by SECRET other NAME</p>"})
        self.refused(done, 7, "pen-game-1.2.3-html5.zip!index.html: matches forbid line 3")

    def test_check7_forbidden_path(self) -> None:
        done = self.leak({"real-name/notes.txt": "plain"})
        self.refused(done, 7, "!real-name/notes.txt: its path matches forbid line 4")

    def test_check7_forbidden_in_binary(self) -> None:
        done = self.leak({"game.wasm": b"\xff\xfe\x00" + FORBIDDEN.upper().encode() + b"\x80"})
        self.refused(done, 7, "!game.wasm: matches forbid line 3")

    def test_check7_forbidden_in_a_nested_zip(self) -> None:
        inner = Path(self.tmp.name) / "inner.zip"
        make_zip(inner, {"credits.txt": FORBIDDEN})
        done = self.leak({"index.html": "ok", "bundle.zip": inner.read_bytes()})
        self.refused(done, 7, "!bundle.zip!credits.txt: matches forbid line 3")

    def test_check7_forbidden_in_a_plain_file(self) -> None:
        self.world.write_config(channels={"html5": "dist/page.html"})
        (self.world.game / "dist" / "page.html").write_text(FORBIDDEN.lower())
        self.refused(self.run_tool("preflight"), 7, "page.html: matches forbid line 3")

    def test_check7_forbidden_in_a_gzip_member(self) -> None:
        done = self.leak({"index.html": "ok", "Build/game.data.gz": gzip.compress(f"by {FORBIDDEN}".encode())})
        self.refused(done, 7, "!Build/game.data.gz(gzip): matches forbid line 3")

    def test_check7_forbidden_in_utf16(self) -> None:
        for encoding in ("utf-16-le", "utf-16-be"):
            done = self.leak({"index.html": "ok", "res.bin": b"\x01" + f"x {FORBIDDEN} y".encode(encoding)})
            self.refused(done, 7, "!res.bin: matches forbid line 3")

    def test_check7_forbidden_split_by_whitespace(self) -> None:
        done = self.leak({"credits.txt": "Secret  Other\n\tName"})
        self.refused(done, 7, "!credits.txt: matches forbid line 3")

    def test_check7_forbidden_in_the_archive_comment(self) -> None:
        artifact = self.world.game / "dist" / "pen-game-1.2.3-html5.zip"
        make_zip(artifact, {"index.html": "ok"}, comment=FORBIDDEN.encode())
        self.refused(self.run_tool("preflight"), 7, "(archive comment): matches forbid line 3")

    def test_check7_scans_what_is_pushed(self) -> None:
        # A build swapped while the owner reads the prompt is not what gets pushed: the scanned copy is.
        artifact = self.world.game / "dist" / "pen-game-1.2.3-html5.zip"
        scanned = sha(artifact.read_bytes())
        key_file = self.world.personas / f"{PEN}.key"

        def swap() -> None:
            make_zip(artifact, {"index.html": FORBIDDEN})
            write_secret(key_file, REAL_KEY)

        code, output = self.run_tty("push", answer="pen-game\n", on_prompt=swap)
        self.assertEqual(0, code, output)
        push = self.pushes()[0]
        self.assertEqual(scanned, push["src_sha256"])
        self.assertEqual(sha(PEN_KEY), push["identity_sha256"])
        self.assert_work_dir_removed()

    def test_check7_missing_forbid_file(self) -> None:
        (self.world.personas / f"{PEN}.forbid").unlink()
        self.refused(self.run_tool("preflight"), 7, "does not exist")

    def test_check7_no_forbid_in_registry(self) -> None:
        del self.world.registry[PEN]["forbid"]
        self.world.write_registry()
        self.refused(self.run_tool("preflight"), 7, "no forbid file")

    def test_check8_status_fails(self) -> None:
        done = self.run_tool("preflight", env=self.world.env(FAKE_BUTLER_FAIL="status"))
        self.refused(done, 8, "exited 1")

    def test_check8_no_butler(self) -> None:
        self.world.write_registry(butler=str(self.world.bin / "nothing"))
        self.refused(self.run_tool("preflight"), 8, "not an executable file")

    def test_api_base_must_be_https_off_loopback(self) -> None:
        done = self.run_tool("preflight", "--api-base", "http://api.example.invalid")
        self.assertEqual(1, done.returncode)
        self.assertIn("must be https", done.stderr)
        self.assertEqual([], self.world.api.requests)


class PushLocal(Base):
    def test_push_after_typing_the_slug(self) -> None:
        code, output = self.run_tty("push", answer="pen-game\n")
        self.assertEqual(0, code, output)
        self.assertEqual(["status", "push", "status"], self.commands())
        argv = self.pushes()[0]["argv"]
        self.assertEqual("-i", argv[0])
        self.assertEqual(["push"], argv[2:3])
        staged = Path(argv[3])
        self.assertTrue(staged.is_relative_to(self.world.tmpdir))
        self.assertEqual("pen-game-1.2.3-html5.zip", staged.name)
        self.assertEqual([f"{PEN_USER}/pen-game:html5", "--userversion", "1.2.3", "--if-changed"], argv[4:])
        self.assertEqual(sha((self.world.game / "dist" / "pen-game-1.2.3-html5.zip").read_bytes()),
                         self.pushes()[0]["src_sha256"])
        self.assertTrue(all(not call["env_has_key"] for call in self.world.calls()))
        self.assertIn("read-back: butler status", output)
        self.assertIn("| html5   | 101    | 2001  | 1.2.3   |", output.split("read-back")[1])
        self.assert_work_dir_removed()

    def test_the_prompt_does_not_show_the_slug(self) -> None:
        code, output = self.run_tty("push", answer="no\n")
        self.assertEqual(1, code)
        prompt = next(line for line in output.splitlines() if "Type the game slug" in line)
        self.assertNotIn("pen-game", prompt)

    def test_check9_piped_answer_is_refused(self) -> None:
        self.refused(self.run_tool("push", stdin="pen-game\n"), 9, "terminal")
        self.assertEqual(["status"], self.commands())
        self.assert_work_dir_removed()

    def test_check9_wrong_slug(self) -> None:
        code, output = self.run_tty("push", answer=f"{PEN_USER}/pen-game\n")
        self.assertEqual(1, code)
        self.assertIn("refused at check 9 (confirm): the typed slug does not match", output)
        self.assertEqual(["status"], self.commands())

    def test_check9_terminal_closed(self) -> None:
        code, output = self.run_tty("push", answer=None)
        self.assertEqual(1, code)
        self.assertIn("refused at check 9 (confirm): no confirmation", output)
        self.assertEqual([], self.pushes())

    def test_there_is_no_yes(self) -> None:
        done = self.run_tool("push", "--yes")
        self.assertEqual(2, done.returncode)
        self.assertEqual([], self.world.calls())

    def test_ci_is_refused_off_github_actions(self) -> None:
        env = self.world.env(BUTLER_API_KEY=PEN_KEY, ITCH_PERSONA=PEN)
        for extra in ({}, {"CI": "true"}, {"GITHUB_ACTIONS": "true"}, {"GITHUB_ACTIONS": "1", "CI": "true"}):
            done = self.run_tool("push", "--ci", env={**env, **extra}, butler=True)
            self.assertEqual(1, done.returncode)
            self.assertIn("--ci runs only on GitHub Actions", done.stderr)
            self.assertIn("Local pushes never use --ci", done.stderr)
        self.assertEqual([], self.world.calls())
        self.assertEqual([], self.world.api.requests)

    def test_refusal_before_confirm_pushes_nothing(self) -> None:
        code, output = self.run_tty("push", answer="pen-game\n", env=self.world.env(BUTLER_API_KEY=PEN_KEY))
        self.assertEqual(1, code)
        self.assertIn("refused at check 2", output)
        self.assertEqual([], self.world.calls())

    def test_failed_push_stops_and_still_reads_back(self) -> None:
        make_zip(self.world.game / "dist" / "pen-game-1.2.3-linux.zip", {"run": "x"})
        self.world.write_config(channels={"html5": "dist/pen-game-*-html5.zip", "linux": "dist/*-linux.zip"})
        code, output = self.run_tty("push", answer="pen-game\n", env=self.world.env(FAKE_BUTLER_FAIL="push"))
        self.assertEqual(1, code)
        self.assertEqual(["status", "push", "status"], self.commands())
        self.assertIn("exited 1; stopping", output)

    def test_a_changed_staged_copy_is_not_pushed(self) -> None:
        plan = mock.Mock()
        artifact = itch_release.Artifact("html5", Path("x.zip"), 1, "x.zip", self.world.root / "staged.zip", "0" * 64)
        artifact.staged.write_bytes(b"changed")
        plan.artifacts = [artifact]
        plan.butler.run.return_value = subprocess.CompletedProcess([], 0, "", "")
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(1, itch_release.push(plan))
        self.assertIn("changed after the checks", err.getvalue())
        self.assertEqual([("status", plan.config.target)], [c.args for c in plan.butler.run.call_args_list])


class Ci(Base):
    def ci_env(self, key: str | None = PEN_KEY, persona: str | None = PEN, **extra: str) -> dict[str, str]:
        self.tmpdir = Path(self.tmp.name) / "tmpdir"
        self.tmpdir.mkdir(exist_ok=True)
        env = self.world.env(RUNNER_TEMP=str(self.tmpdir), GITHUB_ACTIONS="true", CI="true", **extra)
        if key is not None:
            env["BUTLER_API_KEY"] = key
        if persona is not None:
            env["ITCH_PERSONA"] = persona
        return env

    def setUp(self) -> None:
        super().setUp()
        # CI has no registry; deleting it proves --ci never reads it.
        (self.world.itch / "personas.toml").unlink()

    def test_ci_push(self) -> None:
        # The leak scan is skipped in --ci: a forbidden string does not stop it.
        make_zip(self.world.game / "dist" / "pen-game-1.2.3-html5.zip", {"index.html": FORBIDDEN})
        done = self.run_tool("push", "--ci", env=self.ci_env(ITCH_KEY_FOR_CI=PEN_KEY), butler=True)
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual(["status", "push", "status"], self.commands())
        digest = hashlib.sha256(PEN_KEY.encode()).hexdigest()
        for call in self.world.calls():
            self.assertFalse(call["env_has_key"])
            self.assertNotIn("ITCH_KEY_FOR_CI", call["env_names"])
            self.assertEqual(0o600, call["identity_mode"])
            self.assertEqual(digest, call["identity_sha256"])
            self.assertFalse(Path(call["identity"]).is_relative_to(self.world.itch))
            self.assertTrue(Path(call["identity"]).is_relative_to(self.tmpdir))
            self.assertFalse(Path(call["identity"]).exists())
        self.assertEqual([], list(self.tmpdir.iterdir()))
        self.assertNotIn("check 7", done.stdout)

    def test_sigterm_removes_the_key_copy(self) -> None:
        env = self.ci_env(FAKE_BUTLER_SLEEP="status")
        process = subprocess.Popen(self.world.argv(("push", "--ci"), butler=True), cwd=self.world.game, env=env,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
        try:
            deadline = time.monotonic() + 30
            while not self.world.calls() and time.monotonic() < deadline:
                time.sleep(0.05)
            call = self.world.calls()[0]
            self.assertTrue(call["identity_exists"])
            self.assertTrue(Path(call["identity"]).name == "key")
            process.send_signal(signal.SIGTERM)
            out, err = process.communicate(timeout=30)
        finally:
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
        self.assertEqual(128 + signal.SIGTERM, process.returncode, err)
        self.assertNotIn(PEN_KEY, out + err)
        self.assertEqual([], list(self.tmpdir.iterdir()))
        self.assertEqual(["status"], self.commands())

    def test_ci_persona_differs(self) -> None:
        done = self.run_tool("preflight", "--ci", env=self.ci_env(persona=REAL), butler=True)
        self.refused(done, 1, "ITCH_PERSONA is 'real-name'")
        self.assertEqual([], self.world.api.requests)

    def test_ci_persona_missing(self) -> None:
        self.refused(self.run_tool("preflight", "--ci", env=self.ci_env(persona=None), butler=True), 1, "ITCH_PERSONA")

    def test_ci_no_key(self) -> None:
        self.refused(self.run_tool("preflight", "--ci", env=self.ci_env(key=None), butler=True), 3, "not set")

    def test_ci_misbound_secret(self) -> None:
        done = self.run_tool("push", "--ci", env=self.ci_env(key=REAL_KEY), butler=True)
        self.refused(done, 4, f"belongs to itch user {REAL_USER}")
        self.assertEqual([], self.world.calls())
        self.assertEqual([], list(self.tmpdir.iterdir()))

    def test_ci_temp_key_removed_after_a_late_refusal(self) -> None:
        done = self.run_tool("push", "--ci", env=self.ci_env(FAKE_BUTLER_FAIL="status"), butler=True)
        self.refused(done, 8)
        self.assertTrue(self.world.calls()[0]["identity_exists"])
        self.assertEqual([], list(self.tmpdir.iterdir()))

    def test_ci_keeps_the_artifact_check(self) -> None:
        self.world.write_config(channels={"html5": "dist/none-*.zip"})
        self.refused(self.run_tool("push", "--ci", env=self.ci_env(), butler=True), 6)


class Personas(Base):
    def test_add_keeps_a_key_of_the_right_account(self) -> None:
        key_file = self.world.personas / f"{PEN}.key"
        key_file.unlink()
        self.world.personas.chmod(0o755)
        done = self.run_tool("persona", "add", PEN, stdin=PEN_KEY + "\n")
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertIn(f"the key belongs to itch user {PEN_USER}", done.stdout)
        self.assertEqual(PEN_KEY, key_file.read_text())
        self.assertEqual(0o600, itch_release.mode_of(key_file))
        self.assertEqual(0o700, itch_release.mode_of(self.world.personas))
        self.assertEqual([f"{PEN}.forbid", f"{PEN}.key", f"{REAL}.forbid", f"{REAL}.key"],
                         sorted(path.name for path in self.world.personas.iterdir()))

    def test_add_refuses_a_key_of_the_other_account(self) -> None:
        key_file = self.world.personas / f"{PEN}.key"
        key_file.unlink()
        done = self.run_tool("persona", "add", PEN, stdin=REAL_KEY + "\n")
        self.assertEqual(1, done.returncode)
        self.assertIn(f"the key belongs to itch user {REAL_USER}", done.stdout)
        self.assertIn("no key file written", done.stderr)
        self.assertFalse(key_file.exists())

    def test_add_refuses_a_rejected_key(self) -> None:
        key_file = self.world.personas / f"{PEN}.key"
        key_file.unlink()
        done = self.run_tool("persona", "add", PEN, stdin=SCOPED_KEY + "\n")
        self.assertEqual(1, done.returncode)
        self.assertIn("HTTP 403", done.stderr)
        self.assertFalse(key_file.exists())

    def test_add_unknown_persona(self) -> None:
        done = self.run_tool("persona", "add", "ghost", stdin=PEN_KEY + "\n")
        self.assertEqual(1, done.returncode)
        self.assertEqual([], self.world.api.requests)

    def test_check_reports_each_persona(self) -> None:
        done = self.run_tool("persona", "check")
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertIn(f"{PEN}: key valid, itch user {PEN_USER} (expected {PEN_USER}), mode 0600: ok", done.stdout)
        self.assertIn(f"{REAL}: key valid, itch user {REAL_USER}", done.stdout)

    def test_check_flags_a_swapped_key_and_a_bad_mode(self) -> None:
        write_secret(self.world.personas / f"{PEN}.key", REAL_KEY)
        (self.world.personas / f"{REAL}.key").chmod(0o640)
        done = self.run_tool("persona", "check")
        self.assertEqual(1, done.returncode)
        self.assertIn(f"{PEN}: key valid, itch user {REAL_USER} (expected {PEN_USER}), mode 0600: MISMATCH", done.stdout)
        self.assertIn("mode 0640: BAD MODE", done.stdout)

    def test_check_one_persona_with_no_key(self) -> None:
        (self.world.personas / f"{REAL}.key").unlink()
        done = self.run_tool("persona", "check", REAL)
        self.assertEqual(1, done.returncode)
        self.assertIn("no key file", done.stdout)

    def test_list(self) -> None:
        (self.world.personas / f"{REAL}.key").unlink()
        done = self.run_tool("persona", "list")
        self.assertEqual(0, done.returncode)
        self.assertIn(f"{PEN}  itch user {PEN_USER}  key file present", done.stdout)
        self.assertIn(f"{REAL}  itch user {REAL_USER}  no key file", done.stdout)
        self.assertEqual([], self.world.api.requests)


class InProcess(unittest.TestCase):
    def test_redact_and_child_env(self) -> None:
        itch_release.remember_secret(PEN_KEY)
        self.assertEqual("a [key] b", itch_release.redact(f"a {PEN_KEY} b"))
        extra = {"BUTLER_API_KEY": "x" * 10, "SOME_COPY": PEN_KEY, "OTHER": PEN_KEY + "\n",
                 "QUOTED": f"Bearer {PEN_KEY}", "BUTLER_HTTP_DEBUG": "1", "ITCHIO_API_KEYS": "abc",
                 "butler_lower": "1", "KEEP_ME": "plain"}
        with mock.patch.dict(os.environ, extra):
            env = itch_release.child_env()
        for name in ("BUTLER_API_KEY", "SOME_COPY", "OTHER", "QUOTED", "BUTLER_HTTP_DEBUG", "ITCHIO_API_KEYS",
                     "butler_lower"):
            self.assertNotIn(name, env)
        self.assertEqual("plain", env["KEEP_ME"])

    def test_an_unexpected_error_is_redacted(self) -> None:
        itch_release.remember_secret(REAL_KEY)
        original = itch_release.cmd_persona

        def boom(*_args: object) -> int:
            raise RuntimeError(f"header Bearer {REAL_KEY}")

        itch_release.cmd_persona = boom
        try:
            import contextlib
            import io
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(1, itch_release.main(["persona", "list"]))
        finally:
            itch_release.cmd_persona = original
        self.assertNotIn(REAL_KEY, err.getvalue())
        self.assertIn("[key]", err.getvalue())

    def test_api_base_rules(self) -> None:
        self.assertEqual("https://api.itch.io", itch_release.check_api_base("https://api.itch.io/"))
        self.assertEqual("http://127.0.0.1:9", itch_release.check_api_base("http://127.0.0.1:9"))
        with self.assertRaises(itch_release.Refusal):
            itch_release.check_api_base("http://api.itch.io")

    def test_help(self) -> None:
        done = subprocess.run([sys.executable, "-I", str(KIT / "itch_release.py"), "--help"],
                              capture_output=True, text=True)
        self.assertEqual(0, done.returncode)
        for word in ("persona", "preflight", "push", "--ci"):
            self.assertIn(word, done.stdout)


class Scan(unittest.TestCase):
    """scan_artifact in process, on deflated zips."""

    ENTRIES = [(3, FORBIDDEN), (5, "Émile Zoë")]

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def scan(self, members: dict[str, str | bytes], comment: bytes = b"") -> list[str]:
        path = self.root / "build.zip"
        make_zip(path, members, comment)
        return itch_release.scan_artifact(path, self.ENTRIES)

    def refuses(self, members: dict[str, str | bytes], *phrases: str) -> None:
        with self.assertRaises(itch_release.Refusal) as caught:
            self.scan(members)
        self.assertEqual(7, caught.exception.step)
        for phrase in phrases:
            self.assertIn(phrase, caught.exception.message)

    def test_clean_build(self) -> None:
        self.assertEqual([], self.scan({"index.html": "<p>ok</p>", "data.bin": bytes(range(256)) * 10,
                                        "inner.zip": zip_bytes({"a.txt": "fine"})}))

    def test_raw_zip_bytes_hide_a_deflated_member(self) -> None:
        # The fixture deflates, so these tests prove the scan reads members, not the raw archive.
        path = self.root / "build.zip"
        make_zip(path, {"credits.txt": FORBIDDEN * 20})
        self.assertNotIn(FORBIDDEN.encode(), path.read_bytes())
        self.assertEqual(["build.zip!credits.txt: matches forbid line 3"], itch_release.scan_artifact(path, self.ENTRIES))

    def test_gzip_xz_and_bzip2_members(self) -> None:
        import bz2
        import lzma
        found = self.scan({"Build/a.data.gz": gzip.compress(FORBIDDEN.encode()),
                           "Build/b.unityweb": gzip.compress(FORBIDDEN.encode()),
                           "c.xz": lzma.compress(FORBIDDEN.encode()), "d.bz2": bz2.compress(FORBIDDEN.encode())})
        for label in ("Build/a.data.gz(gzip)", "Build/b.unityweb(gzip)", "c.xz(xz)", "d.bz2(bzip2)"):
            self.assertIn(f"build.zip!{label}: matches forbid line 3", found)

    def test_brotli_and_zstd_are_refused(self) -> None:
        self.refuses({"Build/a.data.br": b"\x1b\x00\x00"}, "Build/a.data.br", "cannot read")
        self.refuses({"Build/a.unityweb": b"\x1b\x00\x00"}, "Build/a.unityweb")
        self.refuses({"a.zst": b"\x28\xb5\x2f\xfd\x00"}, "zstd")

    def test_a_corrupt_gzip_member_is_refused(self) -> None:
        self.refuses({"a.gz": b"\x1f\x8b\x08\x00garbage"}, "a.gz", "gzip")

    def test_utf16_in_both_orders_and_offsets(self) -> None:
        for encoding in ("utf-16-le", "utf-16-be"):
            for prefix in (b"", b"\x00"):
                found = self.scan({"r.bin": prefix + f"made by {FORBIDDEN.upper()}".encode(encoding)})
                self.assertEqual(["build.zip!r.bin: matches forbid line 3"], found, (encoding, prefix))

    def test_whitespace_runs(self) -> None:
        self.assertEqual(["build.zip!c.txt: matches forbid line 3"], self.scan({"c.txt": "secret\r\nother   NAME"}))

    def test_comments(self) -> None:
        path = self.root / "build.zip"
        import zipfile
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            info = zipfile.ZipInfo("a.txt")
            info.comment = FORBIDDEN.encode()
            archive.writestr(info, "ok")
            archive.comment = b"by " + FORBIDDEN.encode()
        found = itch_release.scan_artifact(path, self.ENTRIES)
        self.assertIn("build.zip (archive comment): matches forbid line 3", found)
        self.assertIn("build.zip!a.txt (comment): matches forbid line 3", found)

    def test_non_ascii_entry_in_a_non_utf8_member(self) -> None:
        found = self.scan({"g.wasm": b"\xff\xfe\x80" + "ÉMILE ZOË".encode() + b"\xc0"})
        self.assertEqual(["build.zip!g.wasm: matches forbid line 5"], found)

    def test_match_across_a_chunk_boundary(self) -> None:
        with mock.patch.object(itch_release, "CHUNK_BYTES", 7):
            self.assertEqual(["build.zip!a.txt: matches forbid line 3"], self.scan({"a.txt": "x" * 30 + FORBIDDEN}))

    def test_nested_zip_with_a_stub_in_front(self) -> None:
        found = self.scan({"setup.exe": b"MZ stub " * 100 + zip_bytes({"credits.txt": FORBIDDEN})})
        self.assertIn("build.zip!setup.exe!credits.txt: matches forbid line 3", found)

    def test_big_nested_zip_spools_and_is_opened(self) -> None:
        inner = zip_bytes({"pad.bin": os.urandom(4096), "credits.txt": FORBIDDEN})
        with mock.patch.object(itch_release, "SPOOL_BYTES", 1024):
            found = self.scan({"bundle.zip": inner})
        self.assertEqual(["build.zip!bundle.zip!credits.txt: matches forbid line 3"], found)

    def test_depth_limit_is_refused(self) -> None:
        data = zip_bytes({"a.txt": "fine"})
        for level in range(itch_release.MAX_DEPTH):
            data = zip_bytes({f"level{level}.zip": data})
        self.refuses({"top.zip": data}, "nested more than")

    def test_unreadable_nested_zip_is_refused(self) -> None:
        good = zip_bytes({"a.txt": "fine " * 100})
        # Corrupt only the deflated data, so the central directory still says it is a zip.
        start = good.index(b"a.txt") + len(b"a.txt")
        end = good.index(b"PK\x01\x02")
        broken = good[:start] + bytes(byte ^ 0x55 for byte in good[start:end]) + good[end:]
        self.refuses({"inner.zip": broken}, "inner.zip")


class Guard(Base):
    def setUp(self) -> None:
        super().setUp()
        self.guard = self.world.home / "bin" / "butler"
        self.guard.parent.mkdir()
        self.guard.write_text(install_guard((KIT / "butler_guard.py").read_text(), self.world.butler, self.world.itch))
        self.guard.chmod(0o755)
        self.key = self.world.personas / f"{PEN}.key"
        self.other_key = self.world.personas / f"{REAL}.key"

    def butler(self, *args: str, **env: str) -> subprocess.CompletedProcess:
        done = subprocess.run([sys.executable, "-I", str(self.guard), *args], capture_output=True, text=True,
                              env=self.world.env(**env), timeout=30)
        self.assert_no_leak(done)
        return done

    def assert_refused(self, done: subprocess.CompletedProcess, phrase: str) -> None:
        self.assertEqual(1, done.returncode, done.stderr)
        self.assertIn(phrase, done.stderr)
        self.assertIn("itch-release push", done.stderr)
        self.assertEqual([], self.world.calls())

    def test_read_only_commands_pass(self) -> None:
        for command in ("version", "help", "validate", "auditzip", "diff"):
            self.assertEqual(0, self.butler(command, "x").returncode)
        self.assertEqual(0, self.butler("--version").returncode)
        self.assertEqual(0, self.butler("-v", "--context-timeout=5", "version").returncode)
        self.assertEqual(["version", "help", "validate", "auditzip", "diff", "", "version"], self.commands())

    def test_push_login_and_logout_are_always_refused(self) -> None:
        for words in (["push", "b.zip", f"{PEN_USER}/pen-game:html5"], ["push-preview", "b.zip", f"{PEN_USER}/g:c"],
                      ["-i", str(self.key), "push", "b.zip", f"{PEN_USER}/pen-game:html5"],
                      ["-i", str(self.key), "push-preview", "b.zip", f"{PEN_USER}/pen-game:html5"]):
            self.assert_refused(self.butler(*words), "runs only through itch-release")
        for command in ("login", "logout"):
            for words in ([command], ["-i", str(self.key), command], ["-i", str(self.other_key), command]):
                self.assert_refused(self.butler(*words), "itch-release persona add")

    def test_status_needs_a_persona_key(self) -> None:
        for command in ("status", "fetch", "upgrade", "something-new"):
            self.assert_refused(self.butler(command, f"{PEN_USER}/pen-game"), "without -i")

    def test_status_with_the_persona_key_runs(self) -> None:
        for flag in (["-i", str(self.key)], [f"-i{self.key}"], [f"--identity={self.key}"], ["--identity", str(self.key)],
                     ["-v", "-i", str(self.key)], ["-vi", str(self.key)]):
            done = self.butler(*flag, "status", f"{PEN_USER}/pen-game")
            self.assertEqual(0, done.returncode, (flag, done.stderr))
        done = self.butler("status", f"{PEN_USER.upper()}/pen-game:html5", "-i", str(self.key))
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual(7, len(self.world.calls()))
        self.assertEqual(["-i", str(self.key), "status", f"{PEN_USER}/pen-game"], self.world.calls()[0]["argv"])

    def test_flag_value_confusion_is_refused(self) -> None:
        for words, phrase in (
                (["--ignore", "version", "push", "b.zip", f"{PEN_USER}/g:c"], "runs only through itch-release"),
                (["--ignore", "help", "push", "b.zip", f"{PEN_USER}/g:c"], "runs only through itch-release"),
                (["--ignore=x", "push", "b.zip", f"{PEN_USER}/g:c"], "runs only through itch-release"),
                (["-vi", "version", "push", "b.zip", f"{PEN_USER}/g:c"], "runs only through itch-release"),
                (["-iversion", "push", "b.zip", f"{PEN_USER}/g:c"], "runs only through itch-release"),
                (["--unknown", "version", "push", "b", "c"], "not one of butler's global flags"),
                (["-x", "version", "push", "b", "c"], "not one of butler's global flags"),
                (["-vx", "version"], "not one of butler's global flags"),
                (["--verbose=version", "push", "b", "c"], "not one of butler's global flags"),
                (["@args.txt"], "read its arguments from a file"),
                (["version", "@args.txt"], "read its arguments from a file"),
                (["-i", str(self.key), "status", f"{PEN_USER}/g", "-vi", str(self.other_key)], "clustered short flag"),
        ):
            self.assert_refused(self.butler(*words), phrase)

    def test_only_a_registered_key_file(self) -> None:
        forbid = self.world.personas / f"{PEN}.forbid"
        stray = self.world.personas / "stray.key"
        write_secret(stray, PEN_KEY)
        for path in (forbid, stray):
            self.assert_refused(self.butler("-i", str(path), "status", f"{PEN_USER}/pen-game"),
                                "not a persona's key_file")

    def test_target_of_the_other_persona(self) -> None:
        self.assert_refused(self.butler("-i", str(self.other_key), "status", f"{PEN_USER}/pen-game"),
                            f"is not persona {REAL}'s itch user {REAL_USER}")
        self.assert_refused(self.butler("-i", str(self.key), "fetch", f"{REAL_USER}/real-game", "out"),
                            f"is not persona {PEN}'s itch user {PEN_USER}")
        self.assert_refused(self.butler("-i", str(self.key), "status", "--ignore", "x", f"{PEN_USER}/pen-game"),
                            "needs a USER/GAME target")

    def test_two_personas_keys(self) -> None:
        self.assert_refused(self.butler("-i", str(self.key), "status", f"{PEN_USER}/g", "-i", str(self.other_key)),
                            "more than one persona")

    def test_key_outside_personas_is_refused(self) -> None:
        loose = self.world.root / "loose.key"
        write_secret(loose, PEN_KEY)
        self.assert_refused(self.butler("-i", str(loose), "status", f"{PEN_USER}/g"), "not a persona's key_file")

    def test_butler_creds_is_refused(self) -> None:
        creds = self.world.itch / "butler_creds"
        write_secret(creds, PEN_KEY)
        self.assert_refused(self.butler("-i", str(creds), "status", "a/b"), "not a persona's key_file")
        link = self.world.personas / "link.key"
        link.symlink_to(creds)
        self.assert_refused(self.butler("-i", str(link), "status", "a/b"), "not a persona's key_file")

    def test_missing_key_file_is_refused(self) -> None:
        self.assert_refused(self.butler("-i", str(self.world.personas / "typo.key"), "status", "a/b"),
                            "not an existing file")

    def test_env_key_is_refused(self) -> None:
        self.assert_refused(self.butler("-i", str(self.key), "status", f"{PEN_USER}/g", BUTLER_API_KEY=PEN_KEY),
                            "BUTLER_API_KEY is set")

    def test_home_does_not_move_the_installed_guard(self) -> None:
        fake_home = self.world.root / "other-home"
        fake_itch = fake_home / ".config" / "itch"
        (fake_itch / "personas").mkdir(parents=True)
        key = fake_itch / "personas" / f"{PEN}.key"
        write_secret(key, PEN_KEY)
        (fake_itch / "personas.toml").write_text(
            f'schema = 1\n[persona.{PEN}]\nitch_user = "{PEN_USER}"\nkey_file = "personas/{PEN}.key"\n')
        self.assert_refused(self.butler("-i", str(key), "status", f"{PEN_USER}/g", HOME=str(fake_home)),
                            "not a persona's key_file")

    def test_parse(self) -> None:
        self.assertEqual(("push", ["k"], ["a", "b"]),
                         butler_guard.parse(["--address", "x", "-i", "k", "push", "a", "b"]))
        self.assertEqual(("status", [], ["--json"]), butler_guard.parse(["-v", "status", "--json"]))
        self.assertEqual((None, [], []), butler_guard.parse(["--version"]))
        self.assertEqual(("push", ["version"], ["b"]), butler_guard.parse(["-vi", "version", "push", "b"]))
        self.assertEqual(("push", [], ["b"]), butler_guard.parse(["--ignore", "version", "push", "b"]))
        self.assertEqual(("push", [], []), butler_guard.parse(["--no-assume-yes", "--", "push"]))

    def test_tool_mode(self) -> None:
        tool = [sys.executable, "-I", str(KIT / "butler_guard.py")]
        done = subprocess.run([*tool, "check", "--", "push", "a", "b:c"], capture_output=True, text=True,
                              env=self.world.env())
        self.assertEqual(1, done.returncode)
        self.assertIn("refuse", done.stdout)
        done = subprocess.run([*tool, "--help"], capture_output=True, text=True)
        self.assertEqual(0, done.returncode)
        self.assertIn("itch-release push", done.stdout)

    def test_itch_release_will_not_run_the_guard(self) -> None:
        self.world.write_registry(butler=str(self.guard))
        self.refused(self.run_tool("preflight"), 8, "is the itch-kit guard")

    def test_persona_check_reports_the_path_butler(self) -> None:
        on_path = self.world.path_dir / "butler"
        on_path.write_bytes(self.guard.read_bytes())
        on_path.chmod(0o755)
        done = self.run_tool("persona", "check")
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertIn(f"butler on PATH: {on_path} is the guard", done.stdout)
        on_path.unlink()
        on_path.symlink_to(self.world.butler)
        done = self.run_tool("persona", "check")
        self.assertIn(f"WARNING: butler on PATH is {on_path}, not the guard", done.stdout)


if __name__ == "__main__":
    unittest.main()
