import time

from . import keymap, keys, window
from .control import wait_until

ORDER = {"text": 0, "up": 1, "down": 2}

def tap(t, midi, hold):
    code = keymap.scancode(midi)
    return [(t, "down", code), (t + hold, "up", code)]

def chord(t, notes, hold):
    return [e for midi in notes for e in tap(t, midi, hold)]

def text(t, message):
    return [(t, "text", message)]

def end_time(events):
    return max((e[0] for e in events), default=0.0)

def play(events, stop, check_focus=True):
    events = sorted(events, key=lambda e: (e[0], ORDER[e[1]]))
    game = window.foreground()
    if check_focus and not window.is_game(game):
        print(f"게임 창이 앞에 없습니다 (현재 창: {window.title(game)!r})")
        return False

    start = time.perf_counter()
    try:
        for t, kind, value in events:
            if not wait_until(start + t, stop):
                return False
            if kind == "down":
                if check_focus and window.foreground() != game:
                    print("게임 창이 뒤로 가서 멈췄습니다")
                    return False
                keys.press(value)
            elif kind == "up":
                keys.release(value)
            else:
                print(value)
        return True
    finally:
        keys.release_all()

# 개노가다