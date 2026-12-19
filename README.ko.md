# NTE Piano Player

[English](README.md) | 한국어

NTE(Neverness to Everness) 인게임 피아노를 Python으로 자동 연주하는 프로그램입니다.
악보(MIDI 또는 텍스트)를 읽어 게임 건반 음역에 맞게 편곡한 뒤, 키보드 입력으로 건반을 누릅니다.
목표 곡은 모차르트 **터키 행진곡** (Piano Sonata K.331, 3악장 "Rondo alla Turca") 입니다.

- 게임에는 **키보드 입력만** 보냅니다. 사람이 키보드를 치는 것과 같은 경로입니다.
- DLL 인젝션, 게임 메모리 읽기/쓰기, 후킹, 게임 파일 수정은 하지 않습니다.
- 게임 쪽에서 읽는 정보는 "지금 맨 앞에 있는 창 제목이 `NTE`인가" 하나뿐입니다.

> 키보드 매크로도 게임 이용약관에 걸릴 수 있습니다. 본인 책임 하에 사용하세요.

## 빠른 시작

```powershell
pip install -r requirements.txt
python main.py songs/turkish_march.mid --bpm 120
```

1. 게임에서 피아노 연주 화면을 띄웁니다.
2. 위 명령을 실행하면 곡 정보가 출력되고 대기합니다.
3. 게임 창을 클릭해서 맨 앞으로 가져옵니다.
4. **F5** 연주 시작, **F6** 정지, 콘솔에서 **Ctrl+C** 종료.

| 키 | 동작 |
|---|---|
| `F5` | 처음부터 연주 시작 |
| `F6` | 즉시 정지, 눌린 키 전부 해제 |
| `Ctrl+C` (콘솔) | 프로그램 종료 |

F5/F6은 게임으로 전달되지 않게 막아 둡니다. 연주 중 다른 창으로 전환하면 자동으로 멈춥니다.

## 실행 옵션

```
python main.py <악보 파일> [옵션]
```

| 옵션 | 설명 | 예 |
|---|---|---|
| `--bpm N` | 4분음표 기준 템포 | `--bpm 100` |
| `--tempo X` | 원래 템포 대비 배율 (`--bpm`이 없을 때) | `--tempo 0.5` |
| `--max-poly N` | 동시음 한계 (기본: `config.json`) | `--max-poly 4` |
| `--legato` | 8분음표를 스타카토로 줄이지 않음 | |
| `--raw` | 편곡 없이 악보 그대로 연주 | |
| `--no-focus-check` | 게임 창이 앞에 없어도 입력 (테스트용) | |

```powershell
python main.py songs/turkish_march.mid --bpm 80           # 느리게 연습
python main.py songs/turkish_march_short.mid --bpm 120    # 도돌이표 없는 짧은 버전
python main.py songs/twinkle.txt                          # 작은 별
```

## 게임 건반 배치

NTE 피아노는 3줄 x 12키, **반음까지 모두 있는 36키**입니다.
음역은 **E3 ~ D#6** (MIDI 52 ~ 87)이고, 각 줄이 C가 아니라 **E에서 시작**합니다.

| 줄 | E | F | F# | G | G# | A | A# | B | C | C# | D | D# |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 고음 | `1` E5 | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` C6 | `0` | `-` | `=` D#6 |
| 중음 | `Q` E4 | `W` | `E` | `R` | `T` | `Y` | `U` | `I` | `O` C5 | `P` | `[` | `]` D#5 |
| 저음 | `A` E3 | `S` | `D` | `F` | `G` | `H` | `J` | `K` | `L` C4 | `;` | `'` | `Enter` D#4 |

변환 공식: `i = midi - 52` → `줄 = i // 12`, `칸 = i % 12`

## 동작 방식

```
악보 파일 ──▶ 로더 ──▶ 편곡기 ──▶ 플레이어 ──▶ 재생기 ──▶ 키 입력
 .mid/.txt    Song     게임용 Song   이벤트 목록    시간 맞춰    keyboard 모듈
```

1. **로더** (`midi_loader.py`, `text_loader.py`): 악보를 `Note(시작 초, 음높이, 길이 초, 파트)` 목록으로 읽습니다. MIDI 트랙 순서대로 파트 0(오른손), 1(왼손)...
2. **편곡기** (`arranger.py`): 원곡을 게임 피아노에 맞춥니다.
   - 왼손 굴림화음(아주 짧은 음 여러 개 → 박자 음)을 하나의 화음으로 합침
   - 음역 밖 음을 옥타브 단위로 E3~D#6 안으로 이동. 왼손은 원래 베이스가 맨 아래 오도록 쌓음
   - 왼손이 오른손 최고음 위로 올라가면 (베이스 제외) 뺌
   - 동시음 한계를 넘으면 멜로디 > 베이스 > 나머지 순으로 남김
   - 8분음표를 절반 길이로 (악보의 스타카토 표기 반영)
3. **플레이어** (`player.py`): 음을 `(시각, down/up, 스캔코드)` 이벤트로 바꿉니다.
   - 같은 키를 다시 칠 때 이전 음을 미리 떼고, 너무 빠른 연타는 짧은 쪽(꾸밈음)을 버림
   - 최소 누름 시간 보장
4. **재생기** (`sequence.py`, `control.py`): 이벤트를 정확한 시각에 실행합니다.
   - F5/F6 핫키, 별도 연주 스레드, 정지/예외 시 모든 키 해제
   - 게임 창이 뒤로 가면 즉시 정지

## 사용 기술

| 영역 | 기술 | 용도 |
|---|---|---|
| 언어 | Python 3.12 | |
| 키 입력 | [`keyboard`](https://pypi.org/project/keyboard/) | 스캔코드로 키 누름/뗌, F5/F6 전역 핫키 |
| MIDI | [`mido`](https://pypi.org/project/mido/) | MIDI 파싱, 도돌이표 펼친 MIDI 저장 |
| Win32 (`ctypes`) | `GetForegroundWindow`, `GetWindowTextW` | 맨 앞 창이 게임인지 확인 |
| | `timeBeginPeriod(1)` | Windows 타이머 해상도 15.6ms → 1ms |
| | `SetThreadPriority` | 연주 스레드 우선순위 높임 |
| 테스트 | `unittest` | 매핑, 로더, 편곡, 플레이어, 재생 |

### 타이밍

Windows 기본 타이머로 기다리면 음이 평균 6.6ms, 최대 14ms 늦게 나갑니다.
1ms 타이머 해상도 + 마지막 3ms는 `sleep(0)`으로 정밀 대기 + 스레드 우선순위 높임으로
실측 **키 442번 기준 평균 0.02ms, 최대 0.53ms** 지연입니다.

### 스캔코드 입력

키를 이름(`"q"`)이 아니라 물리 위치 코드(Set 1 스캔코드, 예: Q = `0x10`)로 보냅니다.
한/영 상태나 키보드 레이아웃과 상관없이 같은 건반이 눌립니다.

## 프로젝트 구조

```
NTE_Guitar/
├─ main.py                  실행 진입점
├─ config.json              피아노 특성값
├─ requirements.txt
├─ nte_piano/
│  ├─ keymap.py             음높이 ↔ 게임 키(스캔코드), 음이름 파싱
│  ├─ keys.py               키 누름/뗌, 눌린 키 추적
│  ├─ window.py             맨 앞 창 확인
│  ├─ control.py            F5/F6 핫키, 연주 스레드, 정밀 대기
│  ├─ sequence.py           이벤트 재생
│  ├─ score.py              Note, Song
│  ├─ midi_loader.py        MIDI 로더
│  ├─ text_loader.py        텍스트 악보 로더
│  ├─ arranger.py           게임용 편곡
│  ├─ player.py             Song → 키 이벤트
│  └─ config.py             config.json 로드
├─ songs/
│  ├─ turkish_march.mid         터키 행진곡 전곡 (도돌이표 포함)
│  ├─ turkish_march_short.mid   도돌이표 없는 원본
│  ├─ twinkle.txt               작은 별 (텍스트 악보)
│  └─ README.md                 악보 출처와 편곡 메모
├─ tools/
│  ├─ key_tester.py         건반 매핑 확인
│  ├─ probe.py              게임 피아노 특성 측정
│  └─ unfold_repeats.py     MIDI 도돌이표 펼치기
└─ tests/                   단위 테스트
```

## 설정 (`config.json`)

| 키 | 기본값 | 의미 |
|---|---|---|
| `min_hold_ms` | 30 | 키를 누르고 있는 최소 시간 |
| `min_repeat_ms` | 60 | 같은 키를 다시 누를 수 있는 최소 간격 |
| `release_gap_ms` | 15 | 같은 키를 뗀 뒤 다시 누르기까지 간격 |
| `max_polyphony` | 6 | 동시에 누를 수 있는 키 수 (측정: 6음 모두 소리남) |

값은 `tools/probe.py`로 측정해서 맞춥니다.

## 텍스트 악보 형식

```
title: 작은 별
bpm: 100
# 주석은 줄 맨 앞이나 공백 뒤의 #부터
C4:1 C4:1 G4:1 G4:1        음이름:박자 (4분음표 = 1, 분수 가능: 1/3)
[E3 G3 C4]:2               화음
R:1                        쉼표
---                        새 파트 (시간을 처음으로 되돌림 → 왼손 등)
E3:2 F3:2
```

## 도구

```powershell
python tools/key_tester.py                      # F5 → E3 한 번
python tools/key_tester.py --chromatic          # 36키 전체 반음계
python tools/key_tester.py --notes D#4 G#4      # 특정 음

python tools/probe.py chord     # 동시음 몇 개까지 나는지
python tools/probe.py repeat    # 같은 키 연타 한계
python tools/probe.py run       # 빠른 다른 키 연속 (터키 행진곡 첫 동기)
python tools/probe.py hold      # 최소 누름 시간
python tools/probe.py sustain   # 길게 누르면 소리가 유지되는지

python tools/unfold_repeats.py <원본.mid> <결과.mid> "0-16x2,16-48x2,..."
```

## 테스트

```powershell
python -m unittest discover -s tests
```

건반 매핑, 텍스트/MIDI 로더, 편곡 규칙, 터키 행진곡 전곡 검증(음역, 동시음, 손 교차, 도돌이표), 재생기 동작을 확인합니다.

## 문제 해결

| 증상 | 해결 |
|---|---|
| 소리가 안 남 | 게임이 관리자 권한으로 실행 중이면 PowerShell도 관리자 권한으로 실행 |
| "게임 창이 앞에 없습니다" | F5 누르기 전에 게임 창을 클릭 |
| 빠른 구간이 뭉개짐 | `--bpm`을 낮춰 보고, `probe.py run`/`repeat`로 한계를 측정해 `config.json` 조정 |
| 소리가 너무 끊김 | `--legato` |

## 악보 출처

터키 행진곡 MIDI: [Mutopia Project #108](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=108) (Rune Zedeler 조판, Public Domain).
자세한 내용은 [`songs/README.md`](songs/README.md).
