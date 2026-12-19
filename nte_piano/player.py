# 연주

from collections import defaultdict
from dataclasses import dataclass, field
from . import keymap
from .score import Note

LEAD_IN = 0.2  # F5를 누르고 기달리는 타임

@dataclass
class Report:
    notes_in: int = 0
    played: int = 0
    out_of_range: list = field(default_factory=list)
    skipped: list = field(default_factory=list)
    max_chord: int = 0
    length: float = 0.0

    def lines(self, cfg):
        lines = [f"연주: {self.played}/{self.notes_in}음, {self.length:.1f}초, 최대 동시음 {self.max_chord}"]
        if self.out_of_range:
            names = " ".join(sorted({keymap.note_name(n.midi) for n in self.out_of_range}))
            lines.append(f"  음역 밖이라 뺀 음 {len(self.out_of_range)}개: {names}")
        if self.skipped:
            lines.append(f"  같은 키 연타가 너무 빨라 뺀 꾸밈음 {len(self.skipped)}개")
        if self.max_chord > cfg.max_polyphony:
            lines.append(f"  동시음 {self.max_chord}개가 설정 한계 {cfg.max_polyphony}개를 넘습니다")
        return lines

def _thin(notes, min_repeat, report):
    kept = []
    for n in sorted(notes):
        if kept and n.start - kept[-1].start < min_repeat - 1e-9:
            if n.dur > kept[-1].dur:
                report.skipped.append(kept[-1])
                kept[-1] = n
            else:
                report.skipped.append(n)
            continue
        kept.append(n)
    return kept

def build(song, cfg, tempo=1.0, lead_in=LEAD_IN):
    if tempo <= 0:
        raise ValueError("tempo는 0보다 커야 합니다")
    report = Report(notes_in=len(song.notes))
    min_hold = cfg.min_hold_ms / 1000
    gap = cfg.release_gap_ms / 1000
    min_repeat = max(cfg.min_repeat_ms / 1000, min_hold + gap)

    by_key = defaultdict(list)
    for n in song.notes:
        if keymap.in_range(n.midi):
            by_key[n.midi].append(Note(n.start / tempo, n.midi, n.dur / tempo, n.part))
        else:
            report.out_of_range.append(n)

    events = []
    onsets = defaultdict(int)
    for midi, notes in by_key.items():
        code = keymap.scancode(midi)
        kept = _thin(notes, min_repeat, report)
        for n, nxt in zip(kept, kept[1:] + [None]):
            end = n.start + max(n.dur, min_hold)
            if nxt:
                end = min(end, nxt.start - gap)
            end = max(end, n.start + min_hold)
            events += [(lead_in + n.start, "down", code), (lead_in + end, "up", code)]
            onsets[round(n.start, 3)] += 1

    report.played = sum(onsets.values())
    report.max_chord = max(onsets.values(), default=0)
    report.length = max((e[0] for e in events), default=0.0)
    return events, report
