"""Offline checks. The shell fixture replaces SSH before running the launcher."""

import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[2] / "skills/xps-plex/scripts"
spec = importlib.util.spec_from_file_location("player", SCRIPTS / "player.py")
player = importlib.util.module_from_spec(spec)
spec.loader.exec_module(player)


class Playback(unittest.TestCase):
    def test_evidence(self):
        first = ("reuters", "Playing", 10, "corked", b"a")
        for position, frame, expected in [
            (10.00001, b"a", "possible buffering"),
            (14, b"a", "possible frozen"),
            (14, b"b", "playing"),
            (10, b"b", "unverified"),
            (14, None, "unverified"),
            (None, b"a", "unverified"),
        ]:
            with self.subTest(position=position, frame=frame):
                last = ("reuters", "Playing", position, "corked", frame)
                self.assertTrue(player.classify(first, last).startswith(expected))
        self.assertIn("different media channel", player.classify(first, first, "cops-2"))
        paused = ("reuters", "Paused", 10, "absent", b"a")
        self.assertIn("paused", player.classify(paused, paused))
        self.assertEqual(player.classify(paused, first), "unverified")

    def test_refuse_shortcuts(self):
        window = dict(address="0x123", pid=42)
        with patch.object(player, "run") as run, contextlib.redirect_stdout(io.StringIO()):
            with patch.object(player, "target", return_value=None):
                self.assertRaises(SystemExit, player.main, "player-fullscreen")
            with patch.object(player, "target", side_effect=[window, None]):
                self.assertRaises(SystemExit, player.main, "player-fullscreen")
            with patch.object(player, "target", return_value=window):
                for state in ("unknown", "active", "corked", "stream muted", "ambiguous"):
                    with patch.object(player, "audio", return_value=state):
                        self.assertRaises(SystemExit, player.main, "unmute")
            run.assert_not_called()

    def test_fixed_keys(self):
        window = dict(address="0x123", pid=42, fullscreen=2)
        with (patch.object(player, "run", return_value="ok") as run,
              patch.object(player, "target", return_value=window),
              patch.object(player, "audio", return_value="absent"),
              patch.object(player, "sample", return_value=(None,) * 5),
              patch.object(player.time, "sleep"), contextlib.redirect_stdout(io.StringIO())):
            for action, key in [("unmute", "m"), ("player-fullscreen", "f")]:
                run.reset_mock()
                player.main(action)
                calls = [c.args for c in run.call_args_list if c.args[0] == "hyprctl"]
                self.assertEqual(len(calls), 1)
                self.assertIn(f'key="{key}"', calls[0][2])
                self.assertIn("address:0x123", calls[0][2])


class Launcher(unittest.TestCase):
    def launch(self, *args):
        # Capture the generated remote script. Never connect to a real host.
        return subprocess.run(
            ["bash", "-c", 'ssh() { local body; body=$(cat); bash -n <<<"$body" || return 1; printf "%s\\n" "$body"; }; source "$@"', "fixture",
             str(SCRIPTS / "xps-plex.sh"), *args],
            env={"PATH": os.defpath}, text=True, capture_output=True, timeout=5)

    def test_alias_and_navigation(self):
        for alias, slug in [("reuters", "the-reuters-60"), ("cops", "cops-2"),
                            ("movieitaly", "movieitaly-channel"),
                            ("euronews-it", "euronews-italiano"), ("newsworld", "newsworld")]:
            result = self.launch("change-channel", alias)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(f"PAGE=https://watch.plex.tv/live-tv/channel/{slug}\n", result.stdout)
            self.assertIn('firefox --profile "$PROF" --url "$PAGE"', result.stdout)
            self.assertIn(f"python3 - playback-status {slug} ", result.stdout)

    def test_invalid_channel_never_uses_ssh(self):
        for value in ("", "--help", "a/b", "a;b", "a\nb", "https://example.org", "a"*101):
            result = self.launch("change-channel", value)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)

    def test_remote_shell_syntax(self):
        for args in [("status",), ("start-proxy",), ("open",),
                     ("open", "--browser", "brave", "--windowed"),
                     ("player-fullscreen",), ("unmute",), ("playback-status",)]:
            result = self.launch(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("HYPRLAND_INSTANCE_SIGNATURE", result.stdout)


if __name__ == "__main__":
    unittest.main()
