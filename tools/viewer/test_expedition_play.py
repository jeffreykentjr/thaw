"""The hand-play driver reads its steps strictly. No display is needed."""
from __future__ import annotations

import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.viewer import expedition_play as play


class Steps(unittest.TestCase):
    def test_a_command_is_read_in_order(self) -> None:
        self.assertEqual(play.parse_steps("key m; type 107;key Enter ; wait 2.5;"), [
            ("key", ["m"]), ("type", ["107"]), ("key", ["Enter"]), ("wait", ["2.5"])])

    def test_an_incomplete_or_unknown_step_is_refused(self) -> None:
        for text in ("", ";", "press m", "key", "click 10", "wait soon", "wait 999",
                     "hold f -1", "click 1 nan"):
            with self.subTest(text), self.assertRaises(ValueError):
                play.parse_steps(text)

    def test_every_step_is_documented(self) -> None:
        for name in play.ARGUMENTS:
            self.assertIn(f"\n    {name} ", play.__doc__)


class Endings(unittest.TestCase):
    def test_the_server_stops_waiting_once_the_game_has_gone(self) -> None:
        with tempfile.TemporaryDirectory() as folder, socket.socket(socket.AF_UNIX) as listener:
            listener.bind(f"{folder}/control")
            listener.listen(1)
            with mock.patch.object(play, "CHECK_GAME", 0.01):
                alive = iter([False, False, True])
                self.assertIsNone(play.next_command(listener, lambda: next(alive)))
                with socket.socket(socket.AF_UNIX) as client:
                    client.connect(f"{folder}/control")
                    connection = play.next_command(listener, lambda: False)
                    assert connection is not None
                    with connection:
                        self.assertIsNone(connection.gettimeout())

    @unittest.skipUnless(sys.platform == "linux", "uses a Linux process setting")
    def test_a_killed_launcher_takes_a_paused_child_with_it(self) -> None:
        launcher = subprocess.Popen(
            [sys.executable, "-c",
             "import signal, subprocess, time\n"
             "from tools.viewer.cleanup import die_with_parent\n"
             "child = subprocess.Popen(['sleep', '60'], preexec_fn=die_with_parent())\n"
             "child.send_signal(signal.SIGSTOP)\n"
             "print(child.pid, flush=True)\n"
             "time.sleep(60)\n"],
            cwd=Path(__file__).resolve().parents[2], stdout=subprocess.PIPE, text=True)
        assert launcher.stdout is not None
        with launcher.stdout:
            child = int(launcher.stdout.readline())
            launcher.kill()
            launcher.wait()
        stat = Path(f"/proc/{child}/stat")
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            # Nobody may be there to reap it, so a zombie counts as gone.
            try:
                state = stat.read_text()
            except (FileNotFoundError, ProcessLookupError):
                # The child can be reaped before or during the proc read.
                return
            if state.rsplit(")", 1)[1].split()[0] == "Z":
                return
            time.sleep(0.02)
        os.kill(child, signal.SIGKILL)
        self.fail("the child outlived its launcher")


if __name__ == "__main__":
    unittest.main()
