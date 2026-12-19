# 게임 피아노 측정용

import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from nte_piano import keymap, sequence  # noqa: E402
from nte_piano.control import Controller  # noqa: E402
N = keymap.parse_note
PAUSE = 1.2

def chord_test(t):
    pool = [N(x) for x in ["C4", "E4", "G4", "C5", "E5", "G5"]]
    ev = sequence.text(t, "\n[chord] 따로 친 뒤 동시에 칩니다. 동시에 칠 때 빠지는 음이 있는지 들어보세요.")
    for size in range(1, len(pool) + 1):
        notes = pool[:size]
        names = " ".join(f"{keymap.note_name(m)}[{keymap.label(m)}]" for m in notes)
        ev += sequence.text(t, f"{size}음 따로: {names}")
        for i, m in enumerate(notes):
            ev += sequence.tap(t + i * 0.25, m, 0.15)
        t += size * 0.25 + 0.6
        ev += sequence.text(t, f"{size}음 동시에")
        ev += sequence.chord(t, notes, 0.6)
        t += 0.6 + PAUSE
    return ev, t

def repeat_test(t):
    a4 = N("A4")
    ev = sequence.text(t, "\n[repeat] 같은 키(A4)를 4번씩 칩니다. 4번이 다 안 들리기 시작하는 간격을 기억하세요.")
    for ms in [200, 150, 120, 100, 80, 60, 50, 40, 30, 25, 20]:
        step = ms / 1000
        ev += sequence.text(t, f"간격 {ms}ms")
        for i in range(4):
            ev += sequence.tap(t + i * step, a4, step / 2)
        t += 4 * step + PAUSE
    return ev, t

def run_test(t):
    phrase = [N(x) for x in ["B4", "A4", "G#4", "A4"]] * 2
    ev = sequence.text(t, "\n[run] B4 A4 G#4 A4 x2. 음이 빠지거나 뭉개지기 시작하는 간격을 기억하세요. (4분음표=120이면 125ms)")
    for ms in [150, 125, 110, 100, 90, 80, 70, 60, 50, 40]:
        step = ms / 1000
        ev += sequence.text(t, f"간격 {ms}ms")
        for i, m in enumerate(phrase):
            ev += sequence.tap(t + i * step, m, step * 0.6)
        t += len(phrase) * step + PAUSE
    return ev, t

def hold_test(t):
    a4 = N("A4")
    ev = sequence.text(t, "\n[hold] 누르는 시간별로 A4를 4번씩 칩니다. 4번 다 들리는 가장 짧은 시간을 기억하세요.")
    for ms in [5, 10, 15, 20, 30, 50]:
        ev += sequence.text(t, f"누르는 시간 {ms}ms")
        for i in range(4):
            ev += sequence.tap(t + i * 0.3, a4, ms / 1000)
        t += 4 * 0.3 + PAUSE
    return ev, t

def sustain_test(t):
    a4 = N("A4")
    ev = sequence.text(t, "\n[sustain] A4를 짧게, 그다음 길게 칩니다.")
    ev += sequence.text(t, "짧게 50ms") + sequence.tap(t, a4, 0.05)
    t += 2.5
    ev += sequence.text(t, "길게 1.5초") + sequence.tap(t, a4, 1.5)
    return ev, t + 2.5 + PAUSE

TESTS = {
    "chord": chord_test,
    "repeat": repeat_test,
    "run": run_test,
    "hold": hold_test,
    "sustain": sustain_test,
}

def main():
    parser = argparse.ArgumentParser(description="게임 피아노 특성 측정")
    parser.add_argument("test", choices=[*TESTS, "all"])
    args = parser.parse_args()

    names = list(TESTS) if args.test == "all" else [args.test]
    events, t = [], 0.0
    for name in names:
        ev, t = TESTS[name](t)
        events += ev
    events += sequence.text(t, "\n끝")
    print(f"{', '.join(names)}: 약 {t:.0f}초")

    Controller(lambda stop: sequence.play(events, stop)).run()
if __name__ == "__main__":
    main()
