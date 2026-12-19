# 키

import threading
import keyboard

_lock = threading.Lock()
_held = set()

def press(code):
    with _lock:
        keyboard.press(code)
        _held.add(code)

def release(code):
    with _lock:
        keyboard.release(code)
        _held.discard(code)

def release_all():
    with _lock:
        for code in _held:
            keyboard.release(code)
        _held.clear()
