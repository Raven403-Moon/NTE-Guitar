import re
from fractions import Fraction
from pathlib import Path
from .keymap import parse_note
from .score import Note, Song

TOKEN = re.compile(r"\[[^\]]*\]:\S+|\S+")
COMMENT = re.compile(r"(^|\s)#.*$")

def _beats(value, line_no):
    try:
        beats = Fraction(value)
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"{line_no}번째 줄: 박자 {value!r}를 읽을 수 없습니다") from None
    if beats <= 0:
        raise ValueError(f"{line_no}번째 줄: 박자는 0보다 커야 합니다")
    return beats

def parse(source, title="untitled"):
    bpm = None
    raw = []
    pos = Fraction(0)
    part = 0

    for line_no, line in enumerate(source.splitlines(), 1):
        line = line.strip()
        if line.lower().startswith("title:"):
            title = line.split(":", 1)[1].strip()
            continue
        line = COMMENT.sub("", line).strip()
        if not line:
            continue
        if line.lower().startswith("bpm:"):
            value = float(line.split(":", 1)[1])
            if bpm is not None and value != bpm:
                raise ValueError(f"{line_no}번째 줄: bpm은 한 번만 정할 수 있습니다")
            bpm = value
            continue
        if set(line) == {"-"}:
            pos = Fraction(0)
            part += 1
            continue

        for token in TOKEN.findall(line):
            if ":" not in token:
                raise ValueError(f"{line_no}번째 줄: {token!r}에 박자가 없습니다 (예: C4:1)")
            head, value = token.rsplit(":", 1)
            beats = _beats(value, line_no)
            if head.upper() != "R":
                names = head[1:-1].split() if head.startswith("[") else [head]
                for name in names:
                    try:
                        raw.append((pos, parse_note(name), beats, part))
                    except ValueError as e:
                        raise ValueError(f"{line_no}번째 줄: {e}") from None
            pos += beats

    if bpm is None:
        raise ValueError("bpm이 없습니다")
    spb = 60 / bpm
    notes = sorted(Note(float(s) * spb, m, float(d) * spb, p) for s, m, d, p in raw)
    return Song(title, notes, bpm)

def load(path):
    path = Path(path)
    return parse(path.read_text(encoding="utf-8"), title=path.stem)
