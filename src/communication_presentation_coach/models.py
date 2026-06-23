"""Domain models for the communication coach harness.

All public data structures are immutable dataclasses with validation.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Sequence


class Purpose(Enum):
    """Allowed presentation purposes."""

    INFORM = "inform"
    PERSUADE = "persuade"
    INSPIRE = "inspire"


class Format(Enum):
    """Allowed presentation formats."""

    KEYNOTE = "keynote"
    PITCH = "pitch"
    STANDUP = "standup"
    CLASS = "class"
    PANEL = "panel"


class Axis(Enum):
    """Scoring axes used by the harness."""

    STRUCTURE = "structure"
    PERSUASION = "persuasion"
    CLARITY = "clarity"
    DELIVERY = "delivery"


AXIS_WEIGHTS: dict[Axis, float] = {
    Axis.STRUCTURE: 0.30,
    Axis.PERSUASION: 0.25,
    Axis.CLARITY: 0.25,
    Axis.DELIVERY: 0.20,
}


@dataclass(frozen=True)
class Profile:
    """Captured rhetorical situation."""

    audience: str
    purpose: Purpose
    format: Format
    time_minutes: int
    script: str
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.audience or not self.audience.strip():
            raise ValueError("audience is required")
        if not isinstance(self.purpose, Purpose):
            raise ValueError(f"invalid purpose: {self.purpose}")
        if not isinstance(self.format, Format):
            raise ValueError(f"invalid format: {self.format}")
        if self.time_minutes <= 0:
            raise ValueError("time_minutes must be positive")
        if self.script is None:
            object.__setattr__(self, "script", "")
        if self.notes is None:
            object.__setattr__(self, "notes", "")

    @property
    def has_script(self) -> bool:
        return bool(self.script.strip())


@dataclass(frozen=True)
class Framework:
    """A named rhetoric/structure framework with criteria."""

    name: str
    description: str
    best_for: Sequence[str]
    criteria: Sequence[str]
    citations: Sequence[str] = field(default_factory=tuple)


@dataclass(frozen=True)
class Evidence:
    """A single piece of quoted evidence tied to a score."""

    quote: str
    observation: str


@dataclass(frozen=True)
class AxisScore:
    """Score for one axis with evidence and qualitative note."""

    axis: Axis
    score: float  # 0.0–100.0
    weight: float
    evidence: list[Evidence] = field(default_factory=list)
    note: str = ""

    def __post_init__(self) -> None:
        if not 0.0 <= self.score <= 100.0:
            raise ValueError(f"score must be in [0, 100], got {self.score}")
        if self.weight < 0:
            raise ValueError(f"weight must be non-negative, got {self.weight}")


@dataclass(frozen=True)
class AxisScores:
    """All four axis scores plus aggregate."""

    structure: AxisScore
    persuasion: AxisScore
    clarity: AxisScore
    delivery: AxisScore

    @property
    def aggregate(self) -> float:
        total = sum(s.score * s.weight for s in self.all_axes)
        weight = sum(s.weight for s in self.all_axes)
        return round(total / weight, 1) if weight else 0.0

    @property
    def all_axes(self) -> list[AxisScore]:
        return [self.structure, self.persuasion, self.clarity, self.delivery]


@dataclass(frozen=True)
class Weakness:
    """Identified weakness mapped to an axis and severity."""

    axis: Axis
    description: str
    severity: str  # low | medium | high
    evidence: list[Evidence] = field(default_factory=list)


@dataclass(frozen=True)
class Rewrite:
    """Before/after passage rewrite."""

    before: str
    after: str
    rationale: str
    axis: Axis


@dataclass(frozen=True)
class Drill:
    """Prescribed delivery or clarity drill."""

    title: str
    description: str
    axis: Axis
    effort: str  # low | medium | high
    impact: str  # low | medium | high
    frequency: str = "daily for one week"


@dataclass(frozen=True)
class Roadmap:
    """Coaching roadmap produced from scores and weaknesses."""

    outline: list[str]
    rewrites: list[Rewrite]
    drills: list[Drill]
    time_minutes: int
    offline: bool = False


@dataclass(frozen=True)
class CoachingReport:
    """Final synthesized coaching report."""

    profile: Profile
    frameworks: list[Framework]
    scores: AxisScores
    strengths: list[str]
    weaknesses: list[Weakness]
    roadmap: Roadmap
    offline: bool = False
    sources: list[str] = field(default_factory=list)
