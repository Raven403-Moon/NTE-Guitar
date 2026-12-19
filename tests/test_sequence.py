import sys
import threading
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nte_piano import config, keymap, sequence  # noqa: E402

N = keymap.parse_note


class PlayTest(unittest.TestCase):
    def run_events(self, events, stop=None, focused=True):
        log = []
        with mock.patch.object(sequence.keys, "press", lambda c: log.append(("down", c))), \
             mock.patch.object(sequence.keys, "release", lambda c: log.append(("up", c))), \
             mock.patch.object(sequence.keys, "release_all", lambda: log.append(("all", None))), \
             mock.patch.object(sequence.window, "foreground", lambda: 1), \
             mock.patch.object(sequence.window, "is_game", lambda h: focused), \
             mock.patch.object(sequence.window, "title", lambda h: "other"), \
             mock.patch("builtins.print"):
            ok = sequence.play(events, stop or threading.Event())
        return ok, log

    def test_release_comes_before_repress(self):
        a4 = N("A4")
        code = keymap.scancode(a4)
        ok, log = self.run_events(sequence.tap(0, a4, 0.01) + sequence.tap(0.01, a4, 0.01))
        self.assertTrue(ok)
        self.assertEqual(log, [("down", code), ("up", code), ("down", code), ("up", code), ("all", None)])

    def test_stop_releases_everything(self):
        stop = threading.Event()
        stop.set()
        ok, log = self.run_events(sequence.tap(0, N("E3"), 0.01), stop)
        self.assertFalse(ok)
        self.assertEqual(log, [("all", None)])

    def test_nothing_sent_without_game_focus(self):
        ok, log = self.run_events(sequence.tap(0, N("E3"), 0.01), focused=False)
        self.assertFalse(ok)
        self.assertEqual(log, [])

    def test_config_has_sane_defaults(self):
        cfg = config.load()
        self.assertGreater(cfg.min_repeat_ms, 0)
        self.assertGreaterEqual(cfg.max_polyphony, 1)


if __name__ == "__main__":
    unittest.main()
