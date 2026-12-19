import ctypes
import threading
import time
import traceback
import keyboard
from . import keys

SPIN = 0.003

def wait_until(t, stop):
    while not stop.is_set():
        left = t - time.perf_counter()
        if left <= 0:
            return True
        if left > SPIN:
            stop.wait(left - SPIN)
        else:
            time.sleep(0)
    return False

# 클래스 시작끝
class Controller:
    def __init__(self, play, start_key="f5", stop_key="f6"):
        self.play = play
        self.start_key = start_key
        self.stop_key = stop_key
        self.stop_event = threading.Event()
        self.thread = None
        self.lock = threading.Lock()

    def start(self):
        with self.lock:
            if self.thread and self.thread.is_alive():
                print("이미 연주 중입니다. stop은 F6")
                return
            self.stop_event.clear()
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()

    def stop(self):
        self.stop_event.set()
        keys.release_all()

    def _run(self):
        kernel32 = ctypes.windll.kernel32
        kernel32.SetThreadPriority(kernel32.GetCurrentThread(), 2)
        print("연주 시작")
        try:
            self.play(self.stop_event)
        except Exception:
            traceback.print_exc()
        finally:
            keys.release_all()
            print("정지됨" if self.stop_event.is_set() else "끝", "- F5 다시 시작, Ctrl+C 종료")

    def run(self):
        # Windows 기본 타이머(15.6ms)로는 음이 최대 14ms 늦는다 -> 1ms 해상도로 올림
        winmm = ctypes.windll.winmm
        winmm.timeBeginPeriod(1)
        keyboard.add_hotkey(self.start_key, self.start, suppress=True)
        keyboard.add_hotkey(self.stop_key, self.stop, suppress=True)
        print(f"게임 창을 클릭한 뒤 {self.start_key.upper()} 시작, {self.stop_key.upper()} 정지, Ctrl+C 종료")
        try:
            while True:
                time.sleep(0.2)
        except KeyboardInterrupt:
            pass
        finally:
            self.stop()
            if self.thread:
                self.thread.join(timeout=1)
            keyboard.unhook_all()
            keys.release_all()
            winmm.timeEndPeriod(1)
