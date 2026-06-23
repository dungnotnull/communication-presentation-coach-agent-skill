"""Knowledge-brain reader and citation helper.

Reads SECOND-KNOWLEDGE-BRAIN.md, extracts frameworks, sources, and provides
offline-aware citations. Never performs network calls.
"""
from __future__ import annotations

import pathlib
import re
from typing import Sequence

from communication_presentation_coach.errors import BrainError
from communication_presentation_coach.models import Framework


DEFAULT_BRAIN = pathlib.Path(__file__).resolve().parent.parent.parent / "SECOND-KNOWLEDGE-BRAIN.md"


class KnowledgeBrain:
    """In-memory view of the second-knowledge brain."""

    def __init__(self, path: pathlib.Path | str | None = None) -> None:
        self.path = pathlib.Path(path) if path else DEFAULT_BRAIN
        self._raw: str = ""
        self._frameworks: dict[str, str] = {}
        self._sources: list[str] = []
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            raise BrainError(
                f"Knowledge brain not found: {self.path}",
                {"path": str(self.path)},
            )
        try:
            self._raw = self.path.read_text(encoding="utf-8")
        except OSError as exc:
            raise BrainError(
                f"Unable to read knowledge brain: {exc}",
                {"path": str(self.path)},
            ) from exc
        self._frameworks = _extract_frameworks(self._raw)
        self._sources = _extract_sources(self._raw)

    @property
    def raw(self) -> str:
        return self._raw

    @property
    def frameworks(self) -> dict[str, str]:
        return dict(self._frameworks)

    @property
    def sources(self) -> list[str]:
        return list(self._sources)

    def cite(self, framework_name: str) -> str:
        """Return a citation line for a named framework, or a generic note."""
        key = framework_name.lower()
        for name, desc in self._frameworks.items():
            if name.lower() == key:
                return f"{framework_name}: {desc}"
        return f"{framework_name} (see SECOND-KNOWLEDGE-BRAIN.md)"

    def citations_for(self, names: Sequence[str]) -> list[str]:
        """Return citations for a list of framework names."""
        return [self.cite(name) for name in names]


def _extract_frameworks(text: str) -> dict[str, str]:
    """Pull framework definitions from the brain.

    Looks for lines like ``- **Name:** description`` or ``- Name: description``.
    Strips stray markdown asterisks from both name and description.
    """
    frameworks: dict[str, str] = {}
    pattern = re.compile(
        r"^\s*[-*]\s*\*{0,2}([^*:]+?)\*{0,2}\s*:\s*(.+)$",
        re.MULTILINE | re.IGNORECASE,
    )
    for match in pattern.finditer(text):
        name = match.group(1).strip().strip("*")
        desc = match.group(2).strip().lstrip("*").strip()
        if any(k in (name + " " + desc).lower() for k in FRAMEWORK_KEYWORDS):
            frameworks[name] = desc
    return frameworks


def _extract_sources(text: str) -> list[str]:
    """Pull source table rows from the brain."""
    out: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("|") and stripped.count("|") >= 4:
            cells = [c.strip() for c in stripped.split("|") if c.strip()]
            if cells and cells[0].lower() not in {"title", "source", "---"}:
                out.append(" — ".join(cells[:3]))
    return out


FRAMEWORK_KEYWORDS = {
    "rhetoric",
    "ethos",
    "pathos",
    "logos",
    "minto",
    "pyramid",
    "monroe",
    "motivated sequence",
    "storytelling",
    "cognitive load",
    "signposting",
}


def build_framework(name: str, brain: KnowledgeBrain | None = None) -> Framework:
    """Factory for known frameworks with criteria drawn from the brain.

    Falls back to built-in definitions when the brain does not contain the
    framework so the harness never fails in offline mode.
    """
    brain = brain or KnowledgeBrain()
    definitions: dict[str, dict] = {
        "Aristotle's ethos/pathos/logos": {
            "description": "Balance credibility (ethos), emotion (pathos), and logic (logos).",
            "best_for": ["persuade", "inspire"],
            "criteria": [
                "Speaker establishes credibility",
                "Emotional appeal present",
                "Logical argument structure",
                "Rhetorical balance across appeals",
            ],
        },
        "Minto Pyramid Principle": {
            "description": "Answer first, then grouped supporting arguments — top-down clarity.",
            "best_for": ["inform", "pitch"],
            "criteria": [
                "Main answer surfaced early",
                "Supporting arguments grouped",
                "MECE grouping where possible",
                "Each level answers the question above it",
            ],
        },
        "Monroe's Motivated Sequence": {
            "description": "Attention → need → satisfaction → visualization → action.",
            "best_for": ["persuade", "inspire"],
            "criteria": [
                "Attention step hooks audience",
                "Need establishes problem",
                "Satisfaction presents solution",
                "Visualization paints outcome",
                "Action step is explicit",
            ],
        },
        "Storytelling arc": {
            "description": "Hook, tension, resolution; concrete examples beat abstractions.",
            "best_for": ["inspire", "keynote"],
            "criteria": [
                "Opening hook",
                "Rising tension or challenge",
                "Turning point or insight",
                "Resolution or call to action",
                "Concrete examples over abstractions",
            ],
        },
        "Cognitive load & signposting": {
            "description": "Clear transitions, rule-of-three, callbacks, plain language.",
            "best_for": ["inform", "class", "standup"],
            "criteria": [
                "Signposting words mark transitions",
                "Rule of three used for recall",
                "Jargon defined or removed",
                "Callbacks reinforce key points",
            ],
        },
    }
    key_lookup = {k.lower(): k for k in definitions}
    candidates = [name, name.replace("'s", ""), name.split("(")[0].strip()]
    chosen_key = None
    for candidate in candidates:
        key = candidate.lower()
        if key in key_lookup:
            chosen_key = key_lookup[key]
            break
        for known_key in key_lookup:
            if key in known_key or known_key in key:
                chosen_key = key_lookup[known_key]
                break
        if chosen_key:
            break

    if not chosen_key:
        raise BrainError(f"Unknown framework: {name}")

    definition = definitions[chosen_key]
    return Framework(
        name=chosen_key,
        description=brain.cite(chosen_key) or definition["description"],
        best_for=definition["best_for"],
        criteria=definition["criteria"],
        citations=[chosen_key],
    )
