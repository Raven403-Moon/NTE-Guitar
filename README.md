# NTE Piano Player

English | [한국어](README.ko.md)

A Python auto-player for the in-game piano in NTE (Neverness to Everness).
It reads a score (MIDI or a simple text format), arranges it to fit the game's keyboard range, and plays it by sending key presses.
The target piece is Mozart's **Turkish March** (Piano Sonata K.331, 3rd movement, "Rondo alla Turca").

- Only **keyboard input** is sent to the game, the same path as a person typing.
- No DLL injection, no reading or writing game memory, no hooking, no modified game files.
- The only thing read from the game side is whether the foreground window title is `NTE`.

> Keyboard macros may still violate the game's terms of service. Use at your own risk.

## Quick start

```powershell
pip install -r requirements.txt
python main.py songs/turkish_march.mid --bpm 120
```

1. Open the piano screen in the game.
2. Run the command above. It prints song info and waits.
3. Click the game window to bring it to the front.
4. **F5** starts playing, **F6** stops, **Ctrl+C** in the console quits.

| Key | Action |
|---|---|
| `F5` | Play from the beginning |
| `F6` | Stop immediately and release all keys |
| `Ctrl+C` (console) | Quit |

F5/F6 are blocked from reaching the game. Playback stops automatically if you switch to another window.

## Options

```
python main.py <score file> [options]
```

| Option | Description | Example |
|---|---|---|
| `--bpm N` | Tempo in quarter notes per minute | `--bpm 100` |
| `--tempo X` | Multiplier of the original tempo (when `--bpm` is not set) | `--tempo 0.5` |
| `--max-poly N` | Max simultaneous notes (default from `config.json`) | `--max-poly 4` |
| `--legato` | Do not shorten eighth notes to staccato | |
| `--raw` | Play the score as-is, without arranging | |
| `--no-focus-check` | Send input even if the game is not in front (for testing) | |

```powershell
python main.py songs/turkish_march.mid --bpm 80           # slow practice
python main.py songs/turkish_march_short.mid --bpm 120    # short version without repeats
python main.py songs/twinkle.txt                          # Twinkle Twinkle Little Star
```

## In-game key layout

The NTE piano has 3 rows of 12 keys: **36 keys including all semitones**.
The range is **E3 to D#6** (MIDI 52 to 87), and each row starts on **E**, not C.

| Row | E | F | F# | G | G# | A | A# | B | C | C# | D | D# |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| High | `1` E5 | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` C6 | `0` | `-` | `=` D#6 |
| Middle | `Q` E4 | `W` | `E` | `R` | `T` | `Y` | `U` | `I` | `O` C5 | `P` | `[` | `]` D#5 |
| Low | `A` E3 | `S` | `D` | `F` | `G` | `H` | `J` | `K` | `L` C4 | `;` | `'` | `Enter` D#4 |

Mapping: `i = midi - 52` → `row = i // 12`, `column = i % 12`

## How it works

```
score file ──▶ loader ──▶ arranger ──▶ player ──▶ sequencer ──▶ key input
 .mid/.txt     Song       game Song    events     timed        keyboard
```

1. **Loader** (`midi_loader.py`, `text_loader.py`) reads the score into a list of `Note(start, pitch, duration, part)`. MIDI tracks map to parts in order: 0 (right hand), 1 (left hand), and so on.
2. **Arranger** (`arranger.py`) fits the piece to the game piano.
   - Merges left-hand broken chords (several very short notes leading into a beat) into one chord
   - Moves out-of-range notes into E3–D#6 by octaves, keeping the original bass at the bottom of the left hand
   - Drops left-hand notes (except the bass) that go above the right hand's top note
   - When over the polyphony limit, keeps melody first, then bass, then the rest
   - Halves eighth notes to reflect the staccato marks in the score
3. **Player** (`player.py`) turns notes into `(time, down/up, scancode)` events.
   - Releases a key early before it is struck again, and drops the shorter note (grace notes) when repeats are too fast
   - Enforces a minimum hold time
4. **Sequencer** (`sequence.py`, `control.py`) runs events at the exact time.
   - F5/F6 hotkeys, a separate playback thread, all keys released on stop or error
   - Stops at once if the game window loses focus

## Built with

| Area | Technology | Used for |
|---|---|---|
| Language | Python 3.12 | |
| Key input | [`keyboard`](https://pypi.org/project/keyboard/) | Key down/up by scancode, global F5/F6 hotkeys |
| MIDI | [`mido`](https://pypi.org/project/mido/) | Parsing MIDI, writing MIDI with repeats unfolded |
| Win32 (`ctypes`) | `GetForegroundWindow`, `GetWindowTextW` | Checking that the game is the foreground window |
| | `timeBeginPeriod(1)` | Windows timer resolution 15.6 ms → 1 ms |
| | `SetThreadPriority` | Higher priority for the playback thread |
| Tests | `unittest` | Key mapping, loaders, arranger, player, sequencer |

### Timing

With the default Windows timer, notes came out 6.6 ms late on average and up to 14 ms late.
With 1 ms timer resolution, busy-waiting the last 3 ms with `sleep(0)`, and a raised thread priority,
the measured delay over 442 key presses was **0.02 ms on average and 0.53 ms at most**.

### Scancode input

Keys are sent by physical position (Set 1 scancodes, e.g. Q = `0x10`) instead of by name (`"q"`),
so the same piano key is pressed regardless of IME state or keyboard layout.

## Project structure

```
NTE_Guitar/
├─ main.py                  Entry point
├─ config.json              Piano timing values
├─ requirements.txt
├─ nte_piano/
│  ├─ keymap.py             Pitch ↔ game key (scancode), note name parsing
│  ├─ keys.py               Key down/up, tracking pressed keys
│  ├─ window.py             Foreground window check
│  ├─ control.py            F5/F6 hotkeys, playback thread, precise waiting
│  ├─ sequence.py           Event playback
│  ├─ score.py              Note, Song
│  ├─ midi_loader.py        MIDI loader
│  ├─ text_loader.py        Text score loader
│  ├─ arranger.py           Arranging for the game piano
│  ├─ player.py             Song → key events
│  └─ config.py             Loads config.json
├─ songs/
│  ├─ turkish_march.mid         Turkish March, full (with repeats)
│  ├─ turkish_march_short.mid   Original without repeats
│  ├─ twinkle.txt               Twinkle Twinkle Little Star (text score)
│  └─ README.md                 Score source and arranging notes
├─ tools/
│  ├─ key_tester.py         Check the key mapping
│  ├─ probe.py              Measure the game piano's limits
│  └─ unfold_repeats.py     Unfold repeats in a MIDI file
└─ tests/                   Unit tests
```

## Configuration (`config.json`)

| Key | Default | Meaning |
|---|---|---|
| `min_hold_ms` | 30 | Minimum time a key is held down |
| `min_repeat_ms` | 60 | Minimum interval before the same key can be pressed again |
| `release_gap_ms` | 15 | Gap between releasing and re-pressing the same key |
| `max_polyphony` | 6 | Keys that can be held at once (measured: all 6 sound) |

Tune these with `tools/probe.py`.

## Text score format

```
title: Twinkle Twinkle
bpm: 100
# comments start at # at line start or after a space
C4:1 C4:1 G4:1 G4:1        note:beats (quarter note = 1, fractions allowed: 1/3)
[E3 G3 C4]:2               chord
R:1                        rest
---                        new part (time goes back to the start, e.g. left hand)
E3:2 F3:2
```

## Tools

```powershell
python tools/key_tester.py                      # F5 → play E3 once
python tools/key_tester.py --chromatic          # all 36 keys chromatically
python tools/key_tester.py --notes D#4 G#4      # specific notes

python tools/probe.py chord     # how many simultaneous notes sound
python tools/probe.py repeat    # fastest repeat of the same key
python tools/probe.py run       # fast runs of different keys (Turkish March opening)
python tools/probe.py hold      # minimum hold time
python tools/probe.py sustain   # whether a held key sustains

python tools/unfold_repeats.py <input.mid> <output.mid> "0-16x2,16-48x2,..."
```

## Tests

```powershell
python -m unittest discover -s tests
```

Covers key mapping, text/MIDI loaders, arranging rules, a full check of the Turkish March (range, polyphony, hand crossing, repeats), and sequencer behavior.

## Troubleshooting

| Problem | Fix |
|---|---|
| No sound | If the game runs as administrator, run PowerShell as administrator too |
| Warning that the game window is not in front | Click the game window before pressing F5 |
| Fast passages blur together | Lower `--bpm`, or measure limits with `probe.py run`/`repeat` and adjust `config.json` |
| Notes sound too choppy | Use `--legato` |

## Score source

Turkish March MIDI: [Mutopia Project #108](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=108) (typeset by Rune Zedeler, Public Domain).
See [`songs/README.md`](songs/README.md) for details.
