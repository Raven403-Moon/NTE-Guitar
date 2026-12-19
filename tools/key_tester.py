# 건반 맞게 눌리는지 테스트

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nte_piano import keymap, sequence  # noqa: E402
from nte_piano.control import Controller  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="건반 매핑 확인")
    parser.add_argument("--notes", nargs="+", default=["E3"])
    parser.add_argument("--chromatic", action="store_true", help="E3부터 D#6까지 올라갔다 내려오기")
    parser.add_argument("--interval", type=float, default=0.3)
    parser.add_argument("--hold", type=float, default=0.08)
    parser.add_argument("--no-focus-check", action="store_true")
    args = parser.parse_args()

    if args.chromatic:
        up = list(range(keymap.LOWEST, keymap.HIGHEST + 1))
        notes = up + up[-2::-1]
    else:
        notes = [keymap.parse_note(n) for n in args.notes]

    events = []
    for i, midi in enumerate(notes):
        t = i * args.interval
        events += sequence.text(t, f"{keymap.note_name(midi):>4} [{keymap.label(midi)}]")
        events += sequence.tap(t, midi, args.hold)
    print(f"{len(notes)}음, {sequence.end_time(events):.1f}초")

    Controller(lambda stop: sequence.play(events, stop, not args.no_focus_check)).run()


if __name__ == "__main__":
    main()
