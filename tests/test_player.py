import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nte_piano import keymap, player, text_loader  # noqa: E402
from nte_piano.config import Config  # noqa: E402
from nte_piano.score import Note, Song  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CFG = Config(min_hold_ms=30, min_repeat_ms=60, release_gap_ms=15, max_polyphony=3)
N = keymap.parse_note


def downs(events):
    return sorted(e[0] for e in events if e[1] == "down")


def ups(events):
    return sorted(e[0] for e in events if e[1] == "up")


class TextLoaderTest(unittest.TestCase):
    def test_parts_rests_and_chords(self):
        song = text_loader.parse("bpm: 120\nC4:1 R:1/2 [E4 G4]:0.5\n---\nE3:2")
        self.assertEqual(song.notes, sorted([
            Note(0.0, N("C4"), 0.5), Note(0.75, N("E4"), 0.25), Note(0.75, N("G4"), 0.25),
            Note(0.0, N("E3"), 1.0, 1),
        ]))
        self.assertEqual(song.bpm, 120)

    def test_comments_and_sharps(self):
        song = text_loader.parse("title: 곡 # 1\nbpm: 60  # 느리게\nG#4:1 [C#5 D#5]:1 # 끝\n# 주석")
        self.assertEqual(song.title, "곡 # 1")
        self.assertEqual([n.midi for n in song.notes], [N("G#4"), N("C#5"), N("D#5")])

    def test_errors(self):
        for bad in ["C4:1", "bpm: 60\nC4", "bpm: 60\nX4:1", "bpm: 60\nC4:0", "bpm: 60\nbpm: 70"]:
            with self.assertRaises(ValueError, msg=bad):
                text_loader.parse(bad)


class BuildTest(unittest.TestCase):
    def test_tempo_and_lead_in(self):
        events, _ = player.build(Song("t", [Note(1.0, N("A4"), 0.5)]), CFG, tempo=2.0, lead_in=0.2)
        self.assertEqual(sorted(events), [(0.7, "down", 0x15), (0.95, "up", 0x15)])

    def test_same_key_is_released_early(self):
        song = Song("t", [Note(0.0, N("A4"), 0.5), Note(0.5, N("A4"), 0.5)])
        events, report = player.build(song, CFG, lead_in=0)
        self.assertAlmostEqual(ups(events)[0], 0.485)
        self.assertEqual(report.played, 2)

    def test_too_fast_repeat_keeps_longer_note(self):
        song = Song("t", [Note(0.0, N("A4"), 0.04), Note(0.04, N("A4"), 1.0)])
        events, report = player.build(song, CFG, lead_in=0)
        self.assertEqual(downs(events), [0.04])
        self.assertEqual(report.skipped[0].dur, 0.04)

    def test_min_hold(self):
        events, _ = player.build(Song("t", [Note(0.0, N("A4"), 0.001)]), CFG, lead_in=0)
        self.assertAlmostEqual(ups(events)[0], 0.03)

    def test_out_of_range_is_reported(self):
        song = Song("t", [Note(0.0, N("A2"), 0.5), Note(0.0, N("E3"), 0.5)])
        events, report = player.build(song, CFG)
        self.assertEqual(len(downs(events)), 1)
        self.assertEqual(len(report.out_of_range), 1)

    def test_chord_size_warning(self):
        song = Song("t", [Note(0.0, N(x), 0.5) for x in ["C4", "E4", "G4", "C5"]])
        _, report = player.build(song, CFG)
        self.assertEqual(report.max_chord, 4)
        self.assertTrue(any("한계" in line for line in report.lines(CFG)))

    def test_twinkle(self):
        song = text_loader.load(ROOT / "songs" / "twinkle.txt")
        self.assertEqual(len(song.notes), 66)
        events, report = player.build(song, CFG)
        self.assertEqual(report.played, 66)
        self.assertFalse(report.out_of_range or report.skipped)
        held = set()
        for _, kind, code in sorted(events, key=lambda e: (e[0], kind_order(e[1]))):
            if kind == "down":
                self.assertNotIn(code, held)
                held.add(code)
            else:
                held.discard(code)
        self.assertFalse(held)


def kind_order(kind):
    return 0 if kind == "up" else 1


if __name__ == "__main__":
    unittest.main()
