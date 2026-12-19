# MIDI 도돌이표 펼치기

import argparse
import math
import mido

LEAD = 0.1 # 경계 바로 앞 꾸밈음은 다음 구간꺼로 침

def parse_segments(text):
    segments = []
    for item in text.split(","):
        item = item.strip()
        times = 1
        if "x" in item:
            item, n = item.split("x")
            times = int(n)
        a, b = item.split("-")
        segments += [(float(a), float(b) if b else math.inf)] * times
    return segments

def split_track(track):
    head, notes, open_notes = [], [], {}
    tick = 0
    for msg in track:
        tick += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            open_notes.setdefault((msg.channel, msg.note), []).append((tick, msg.velocity))
        elif msg.type in ("note_on", "note_off"):
            started = open_notes.get((msg.channel, msg.note))
            if started:
                start, vel = started.pop(0)
                notes.append((start, tick, msg.channel, msg.note, vel))
        elif tick == 0 and msg.type != "end_of_track":
            head.append(msg.copy(time=0))
    return head, notes

def unfold_track(track, segments, tpb):
    head, notes = split_track(track)
    last = max((n[1] for n in notes), default=0)
    lead = LEAD * tpb
    timed = []
    cursor = 0
    for a, b in segments:
        start = a * tpb
        end = b * tpb if b != math.inf else last
        for s, e, ch, note, vel in notes:
            if start <= s + lead < end or (b == math.inf and s + lead >= start):
                shift = cursor - start
                timed.append((s + shift, 1, mido.Message("note_on", channel=ch, note=note, velocity=vel)))
                timed.append((e + shift, 0, mido.Message("note_off", channel=ch, note=note, velocity=0)))
        cursor += end - start

    timed.sort(key=lambda x: (x[0], x[1]))
    out = mido.MidiTrack(head)
    now = 0
    for tick, _, msg in timed:
        tick = round(tick)
        out.append(msg.copy(time=tick - now))
        now = tick
    out.append(mido.MetaMessage("end_of_track", time=0))
    return out

def main():
    p = argparse.ArgumentParser(description="MIDI 도돌이표 펼치기 (구간 단위: 4분음표)")
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("segments", help='예: "0-16x2,16-48x2,176-192,176-191,192-"')
    args = p.parse_args()

    mid = mido.MidiFile(args.src)
    segments = parse_segments(args.segments)
    out = mido.MidiFile(type=1, ticks_per_beat=mid.ticks_per_beat)
    for track in mid.tracks:
        out.tracks.append(unfold_track(track, segments, mid.ticks_per_beat))
    out.save(args.dst)
    print(f"{args.dst}: {out.length:.1f}초 (원래 템포 기준)")
if __name__ == "__main__":
    main()
