import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nte_piano import keymap  # noqa: E402

N = keymap.parse_note


class KeymapTest(unittest.TestCase):
    def test_parse_note(self):
        self.assertEqual(N("C4"), 60)
        self.assertEqual(N("E3"), 52)
        self.assertEqual(N("D#6"), 87)
        self.assertEqual(N("g#4"), 68)
        self.assertEqual(N("Bb3"), N("A#3"))

    def test_bad_names(self):
        for bad in ["", "H4", "C", "C#x"]:
            with self.assertRaises(ValueError, msg=bad):
                N(bad)

    def test_name_roundtrip(self):
        for midi in range(keymap.LOWEST, keymap.HIGHEST + 1):
            self.assertEqual(N(keymap.note_name(midi)), midi)

    def test_labels_match_screen(self):
        expected = {
            "E3": "A", "C4": "L", "D#4": "Enter",
            "E4": "Q", "G#4": "T", "A4": "Y", "B4": "I", "C5": "O", "D#5": "]",
            "E5": "1", "C6": "9", "D#6": "=",
        }
        for name, key in expected.items():
            self.assertEqual(keymap.label(N(name)), key, name)

    def test_every_key_is_unique(self):
        codes = {keymap.scancode(m) for m in range(keymap.LOWEST, keymap.HIGHEST + 1)}
        self.assertEqual(len(codes), 36)

    def test_out_of_range(self):
        for midi in (51, 88):
            with self.assertRaises(ValueError):
                keymap.scancode(midi)


if __name__ == "__main__":
    unittest.main()
