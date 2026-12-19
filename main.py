# 실행하는 곳

import argparse
import dataclasses
import sys
from pathlib import Path
from nte_piano import arranger, config, midi_loader, player, sequence, text_loader
from nte_piano.control import Controller

def load_song(path):
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return text_loader.load(path)
    if suffix in (".mid", ".midi"):
        return midi_loader.load(path)
    raise ValueError(f"지원하지 않는 형식입니다: {suffix}")

def main():
    parser = argparse.ArgumentParser(description="아카네 기타(피아노) (s F5, S F6)")
    parser.add_argument("song", type=Path)
    parser.add_argument("--bpm", type=float, help="4분음표 기준 템포")
    parser.add_argument("--tempo", type=float, default=1.0, help="원래 템포 대비 배율")
    parser.add_argument("--max-poly", type=int, help="동시음 한계")
    parser.add_argument("--legato", action="store_true", help="8분음표를 스타카토로 줄이지 않음")
    parser.add_argument("--raw", action="store_true", help="편곡하지 않고 그대로 연주")
    parser.add_argument("--no-focus-check", action="store_true")
    args = parser.parse_args()

    cfg = config.load()
    if args.max_poly:
        cfg = dataclasses.replace(cfg, max_polyphony=args.max_poly)
    try:
        song = load_song(args.song)
    except (OSError, ValueError) as e:
        sys.exit(f"악보를 읽을 수 없습니다: {e}")
    tempo = args.tempo
    if args.bpm:
        if not song.bpm:
            sys.exit("이 악보에는 템포 정보가 없어서 --bpm 대신 --tempo를 써야 합니다")
        tempo = args.bpm / song.bpm
    print(f"곡: {song.title}")
    if not args.raw:
        song, report = arranger.arrange(song, cfg.max_polyphony, staccato=1.0 if args.legato else 0.5)
        print(*report.lines(), sep="\n")
    events, report = player.build(song, cfg, tempo)
    if song.bpm:
        print(f"템포: 4분음표 = {song.bpm * tempo:.0f}")
    print(*report.lines(cfg), sep="\n")

    def play(stop):
        if sequence.play(events, stop, check_focus=not args.no_focus_check):
            print("음악끝")

    Controller(play).run()


if __name__ == "__main__":
    main()
