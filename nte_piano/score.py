# 걍 템포 bpm이랑 같이 쓸꺼

from dataclasses import dataclass, field

@dataclass(frozen=True, order=True)
class Note:
    start: float
    midi: int
    dur: float
    part: int = 0

@dataclass
class Song:
    title: str
    notes: list = field(default_factory=list)
    bpm: float | None = None

    @property
    def length(self):
        return max((n.start + n.dur for n in self.notes), default=0.0)
