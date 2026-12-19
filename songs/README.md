# 악보

| 파일 | 내용 | 길이 (4분음표=120) |
|---|---|---|
| `turkish_march.mid` | 터키 행진곡 전곡, 도돌이표 포함 | 약 3분 43초 |
| `turkish_march_short.mid` | 도돌이표 없이 한 번씩 (Mutopia 원본 그대로) | 약 2분 8초 |
| `twinkle.txt` | 작은 별 | 약 29초 (bpm 100) |

## 출처
W. A. Mozart, Piano Sonata K.331 3악장 "Rondo alla Turca" — [Mutopia Project #108](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=108), Rune Zedeler 조판, Public Domain.

## turkish_march.mid 만든 방법
원본 MIDI는 LilyPond의 `\midi {}`로 만들어져 도돌이표가 펼쳐지지 않았다. 원본 `.ly`의 `\repeat volta` 구조대로 구간(4분음표 단위)을 펼쳤다.

```
python tools/unfold_repeats.py songs/turkish_march_short.mid songs/turkish_march.mid "0-16x2,16-48x2,48-64x2,64-80x2,80-112x2,112-128x2,128-144x2,144-176x2,176-192,176-191,192-"
```

| 구간 | 4분음표 | |
|---|---|---|
| A | 0–16 | x2 |
| B + A' | 16–48 | x2 |
| C (A장조) | 48–64 | x2 |
| D | 64–80 | x2 |
| E | 80–112 | x2 |
| C | 112–128 | x2 |
| A | 128–144 | x2 |
| B + A' | 144–176 | x2 |
| 코다 1번 괄호 | 176–192 | |
| 코다 반복 + 2번 괄호 ~ 끝 | 176–191, 192– | |

## 편곡 메모
- 원본 MIDI에는 스타카토가 반영되지 않아 8분음표가 모두 꽉 찬 길이다. 악보상 8분음표는 거의 전부 스타카토라서 절반 길이로 줄인다 (`--legato`로 끌 수 있음).
- 왼손 굴림화음(`A2 C#3 E3 → A3`)은 하나의 화음으로 합치고, 원래 베이스가 맨 아래에 오게 쌓는다 (`A3 C#4 E4`).
- 왼손 음이 오른손 최고음 이상으로 올라가면 (베이스 제외) 뺀다.
- 원본 MIDI에는 트릴이 들어 있지 않다 (A' 끝 B4 트릴).
