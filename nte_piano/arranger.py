from dataclasses import dataclass
from itertools import takewhile
from . import keymap
from .score import Note, Song

# 원곡을 게임 피아노(E3~D#6, 동시음 제한)에 맞게 바꾸고 단위는 박(4분음표 = 1).
GRACE = 0.06
ROLL_GAP = 0.10
EIGHTH = (0.35, 0.55)
SAME_TIME = 0.005

@dataclass
class Report:
    notes_in: int = 0
    notes_out: int = 0
    rolls: int = 0
    raised: int = 0
    lowered: int = 0
    merged: int = 0
    dropped: int = 0
    shortened: int = 0

    def lines(self):
        return [
            f"편곡: {self.notes_in}음 -> {self.notes_out}음",
            f"  굴림화음 {self.rolls}, 옥타브 올림 {self.raised}, 내림 {self.lowered}, "
            f"중복 합침 {self.merged}, 동시음 초과 {self.dropped}, 스타카토 {self.shortened}",
        ]

def fold(midi):
    while midi < keymap.LOWEST:
        midi += 12
    while midi > keymap.HIGHEST:
        midi -= 12
    return midi

def collapse_rolls(notes, beat, report):
    grace, gap = GRACE * beat, ROLL_GAP * beat
    out = [n for n in notes if n.part == 0]

    for part in sorted({n.part for n in notes} - {0}):
        line = sorted(n for n in notes if n.part == part)
        i = 0
        while i < len(line):
            j = i
            while j + 1 < len(line) and line[j].dur < grace and line[j + 1].start - line[j].start <= gap:
                j += 1
            if j > i and line[j].dur >= grace:
                target = line[j]
                same = takewhile(lambda n: n.start - target.start < SAME_TIME, line[j:])
                dur = max(n.dur for n in same)
                out += [Note(target.start, n.midi, dur, part) for n in line[i:j]]
                report.rolls += j - i
                i = j
            else:
                out.append(line[i])
                i += 1
    return out

def groups(notes):
    out = []
    for n in sorted(notes):
        if out and n.start - out[-1][0].start < SAME_TIME:
            out[-1].append(n)
        else:
            out.append([n])
    return out

# 동시음 넘치면 멜로디 > 베이스 > 나머지 순으로 남김. 옥타브 옮기기 전 음높이로 봐야 진짜 베이스가 남음
def priority(group):
    ordered = sorted(group, key=lambda n: (n.part, -n.midi))
    head = [ordered[0]] if ordered[0].part == 0 else []
    bass = min(group, key=lambda n: n.midi)
    if bass not in head:
        head.append(bass)
    return head + [n for n in ordered if n not in head]

# 같은 타이밍 음들 음역 안에 넣기. 왼손은 베이스가 맨 밑으로 (A3 C#4 E4), 멜로디보다 높으면 뺌
def place(group, limit, report):
    floors = {}
    for n in group:
        if n.part != 0:
            floors[n.part] = min(floors.get(n.part, n.midi), n.midi)
    floors = {part: fold(midi) for part, midi in floors.items()}
    melody = [fold(n.midi) for n in group if n.part == 0]
    top = max(melody) if melody else keymap.HIGHEST + 1
    bass = min(group, key=lambda n: n.midi)

    kept = {}
    for n in priority(group):
        midi = fold(n.midi)
        if n.part != 0:
            while midi < floors[n.part]:
                midi += 12
            if n is not bass and midi >= top:
                report.dropped += 1
                continue
        if midi > keymap.HIGHEST:
            report.dropped += 1
            continue
        if midi > n.midi:
            report.raised += 1
        elif midi < n.midi:
            report.lowered += 1

        if midi in kept:
            report.merged += 1
            if n.dur > kept[midi].dur:
                kept[midi] = Note(n.start, midi, n.dur, kept[midi].part)
        elif len(kept) >= limit:
            report.dropped += 1
        else:
            kept[midi] = Note(n.start, midi, n.dur, n.part)
    return list(kept.values())

# 8분음표 스타카토로 짧게. MIDI엔 꽉 차있어서 그냥 치면 뭉개짐
def articulate(notes, beat, ratio, report):
    lo, hi = EIGHTH[0] * beat, EIGHTH[1] * beat
    out = []
    for n in notes:
        if lo <= n.dur <= hi:
            n = Note(n.start, n.midi, n.dur * ratio, n.part)
            report.shortened += 1
        out.append(n)
    return out

# 굴림화음 합치기 -> 배치 -> 스타카토
def arrange(song, limit, staccato=0.5):
    report = Report(notes_in=len(song.notes))
    beat = 60 / song.bpm if song.bpm else 0.5

    notes = collapse_rolls(song.notes, beat, report)
    placed = []
    for group in groups(notes):
        placed += place(group, limit, report)
    if staccato < 1:
        placed = articulate(placed, beat, staccato, report)

    placed.sort()
    report.notes_out = len(placed)
    return Song(song.title, placed, song.bpm), report
