import json
from dataclasses import dataclass, fields
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "config.json"


# 게임 피아노 특성값. config.json에 있으면 그 값을 씀
@dataclass(frozen=True)
class Config:
    min_hold_ms: float = 30 # 키를 누르고 있는 최소 시간
    min_repeat_ms: float = 60 # 같은 키를 다시 누를 수 있는 최소 간격
    release_gap_ms: float = 15 # 같은 키를 뗀 뒤 다시 누르기까지 간격
    max_polyphony: int = 6 # 동시에 누를 수 있는 키 수

def load(path=PATH):
    if not path.exists():
        return Config()
    data = json.loads(path.read_text(encoding="utf-8"))
    names = {f.name for f in fields(Config)}
    return Config(**{k: v for k, v in data.items() if k in names})
