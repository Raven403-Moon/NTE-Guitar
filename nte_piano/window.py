
# NTE창 아니면 끝나게

import ctypes

user32 = ctypes.windll.user32
GAME_TITLE = "NTE"

def foreground():
    return user32.GetForegroundWindow()

def title(hwnd):
    n = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(n + 1)
    user32.GetWindowTextW(hwnd, buf, n + 1)
    return buf.value

def is_game(hwnd):
    return bool(hwnd) and title(hwnd).strip() == GAME_TITLE
