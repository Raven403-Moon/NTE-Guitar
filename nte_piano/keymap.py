# 건반 매핑

LOWEST = 52 # E3
HIGHEST = 87 # D#6

# 게임 화면 건반 (저음/중음/고음 줄, E부터 D#까지). 스캔코드라 한/영 상관없음
ROWS = [
    [("A", 0x1E), ("S", 0x1F), ("D", 0x20), ("F", 0x21), ("G", 0x22), ("H", 0x23),
     ("J", 0x24), ("K", 0x25), ("L", 0x26), (";", 0x27), ("'", 0x28), ("Enter", 0x1C)],
    [("Q", 0x10), ("W", 0x11), ("E", 0x12), ("R", 0x13), ("T", 0x14), ("Y", 0x15),
     ("U", 0x16), ("I", 0x17), ("O", 0x18), ("P", 0x19), ("[", 0x1A), ("]", 0x1B)],
    [("1", 0x02), ("2", 0x03), ("3", 0x04), ("4", 0x05), ("5", 0x06), ("6", 0x07),
     ("7", 0x08), ("8", 0x09), ("9", 0x0A), ("0", 0x0B), ("-", 0x0C), ("=", 0x0D)],
]

NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
STEPS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def in_range(midi):
    return LOWEST <= midi <= HIGHEST


def _key(midi):
    if not in_range(midi):
        raise ValueError(f"{note_name(midi)}은(는) 게임 음역(E3~D#6) 밖입니다")
    # 줄이 C가 아니라 E부터라 E3 기준으로 셈
    i = midi - LOWEST
    return ROWS[i // 12][i % 12]


def scancode(midi):
    return _key(midi)[1]


def label(midi):
    return _key(midi)[0]


# "G#4" -> 68 이런식 (C4 = 60)
def parse_note(name):
    s = name.strip()
    if not s or s[0].upper() not in STEPS:
        raise ValueError(f"잘못된 음이름: {name!r}")
    letter, rest = s[0].upper(), s[1:]
    shift = 0
    while rest[:1] in ("#", "b"):
        shift += 1 if rest[0] == "#" else -1
        rest = rest[1:]
    try:
        octave = int(rest)
    except ValueError:
        raise ValueError(f"잘못된 음이름: {name!r}") from None
    return (octave + 1) * 12 + STEPS[letter] + shift


def note_name(midi):
    return f"{NAMES[midi % 12]}{midi // 12 - 1}"
