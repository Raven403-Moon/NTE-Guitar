# 틱 BPM

from bisect import bisect_right
from pathlib import Path
import mido
from .score import Note, Song

DRUMS = 9

def _tempo_changes(mid):
    changes = {0: 500000}
    for track in mid.tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.type == "set_tempo":
                changes[tick] = msg.tempo
    return sorted(changes.items())

def _clock(mid):
    changes = _tempo_changes(mid)
    ticks = [t for t, _ in changes]
    offsets = [0.0]
    for (t0, tempo), (t1, _) in zip(changes, changes[1:]):
        offsets.append(offsets[-1] + (t1 - t0) * tempo / 1e6 / mid.ticks_per_beat)

    def seconds(tick):
        i = bisect_right(ticks, tick) - 1
        t0, tempo = changes[i]
        return offsets[i] + (tick - t0) * tempo / 1e6 / mid.ticks_per_beat

    return seconds, 60e6 / changes[0][1]

def load(path):
    path = Path(path)
    mid = mido.MidiFile(path)
    seconds, bpm = _clock(mid)
    notes = []
    part = 0

    for track in mid.tracks:
        tick = 0
        sounding = {}
        found = False
        for msg in track:
            tick += msg.time
            if msg.type not in ("note_on", "note_off") or msg.channel == DRUMS:
                continue
            key = (msg.channel, msg.note)
            if msg.type == "note_on" and msg.velocity > 0:
                sounding.setdefault(key, []).append(tick)
            elif sounding.get(key):
                start, end = seconds(sounding[key].pop(0)), seconds(tick)
                if end > start:
                    notes.append(Note(start, msg.note, end - start, part))
                    found = True
        if found:
            part += 1

    return Song(path.stem, sorted(notes), bpm)
