import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nte_piano import arranger, keymap, midi_loader, player  # noqa: E402
from nte_piano.config import Config  # noqa: E402
from nte_piano.score import Note, Song  # noqa: E402

N = keymap.parse_note
ROOT = Path(__file__).resolve().parent.parent


def names(notes):
    return sorted(keymap.note_name(n.midi) for n in notes)


def arrange(notes, limit=8, staccato=1.0):
    return arranger.arrange(Song("t", notes, bpm=60), limit, staccato)


class ArrangerTest(unittest.TestCase):
    def test_fold_into_range(self):
        song, report = arrange([Note(0, N("D2"), 1, 1), Note(1, N("E6"), 1, 0)])
        self.assertEqual([keymap.note_name(n.midi) for n in song.notes], ["D4", "E5"])
        self.assertEqual((report.raised, report.lowered), (1, 1))

    def test_left_hand_roll_keeps_root_at_bottom(self):
        roll = [Note(0.9, N("A2"), 0.026, 1), Note(0.93, N("C#3"), 0.026, 1),
                Note(0.96, N("E3"), 0.026, 1), Note(1.0, N("A3"), 0.5, 1)]
        song, report = arrange(roll)
        self.assertEqual(report.rolls, 3)
        self.assertTrue(all(n.start == 1.0 and n.dur == 0.5 for n in song.notes))
        self.assertEqual(names(song.notes), ["A3", "C#4", "E4"])

    def test_right_hand_grace_notes_stay(self):
        grace = [Note(0.94, N("G5"), 0.026, 0), Note(0.97, N("A5"), 0.026, 0), Note(1.0, N("B5"), 0.5, 0)]
        song, report = arrange(grace)
        self.assertEqual(report.rolls, 0)
        self.assertEqual([n.start for n in song.notes], [0.94, 0.97, 1.0])

    def test_limit_keeps_melody_and_bass(self):
        notes = [Note(0, N(x), 1, 0) for x in ["C#5", "E5", "A5"]] + \
                [Note(0, N(x), 1, 1) for x in ["A3", "C#4", "E4"]]
        song, report = arrange(notes, limit=3)
        self.assertEqual(names(song.notes), ["A3", "A5", "E5"])
        self.assertEqual(report.dropped, 3)

    def test_bass_is_picked_by_original_pitch(self):
        notes = [Note(0, N(x), 1, 1) for x in ["A2", "C#3", "E3"]] + \
                [Note(0, N(x), 1, 0) for x in ["A4", "A5"]]
        song, _ = arrange(notes, limit=3)
        self.assertEqual(names(song.notes), ["A3", "A4", "A5"])

    def test_eighths_become_staccato(self):
        notes = [Note(0, N("A4"), 0.5, 0), Note(0.5, N("A4"), 0.25, 0), Note(1, N("A4"), 1.0, 0)]
        song, report = arrange(notes, staccato=0.5)
        self.assertEqual([n.dur for n in song.notes], [0.25, 0.25, 1.0])
        self.assertEqual(report.shortened, 1)


class TurkishMarchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full = midi_loader.load(ROOT / "songs" / "turkish_march.mid")
        cls.short = midi_loader.load(ROOT / "songs" / "turkish_march_short.mid")

    def test_repeats_unfolded(self):
        self.assertEqual(self.short.bpm, 60)
        self.assertAlmostEqual(self.short.length, 255.0, places=1)
        self.assertAlmostEqual(self.full.length, 446.0, places=1)
        self.assertEqual(self.full.notes[:40], self.short.notes[:40])

    def test_playable_at_120(self):
        song, _ = arranger.arrange(self.full, 6)
        self.assertTrue(all(keymap.in_range(n.midi) for n in song.notes))
        _, report = player.build(song, Config(max_polyphony=6), tempo=2.0)
        self.assertFalse(report.out_of_range)
        self.assertLessEqual(report.max_chord, 6)
        self.assertTrue(all(n.dur < 0.1 for n in report.skipped))

    def test_left_hand_never_above_melody(self):
        song, _ = arranger.arrange(self.full, 6)
        by_time = {}
        for n in song.notes:
            by_time.setdefault(round(n.start, 3), []).append(n)
        for t, group in by_time.items():
            right = [n.midi for n in group if n.part == 0]
            left = [n.midi for n in group if n.part == 1]
            if right and left:
                self.assertLess(max(left), max(right), t)


if __name__ == "__main__":
    unittest.main()
