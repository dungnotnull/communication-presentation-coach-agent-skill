"""Framework selector — match purpose/format to named frameworks."""
from __future__ import annotations

from communication_presentation_coach.brain import KnowledgeBrain, build_framework
from communication_presentation_coach.errors import FrameworkError
from communication_presentation_coach.models import Format, Framework, Profile, Purpose


def select_frameworks(
    profile: Profile,
    brain: KnowledgeBrain | None = None,
    minimum: int = 2,
) -> list[Framework]:
    """Return ≥2 named frameworks matched to the talk's purpose and format.

    The selector always includes a clarity/cognitive-load lens and is
    deterministic: it never invents unsupported frameworks.

    Args:
        profile: Validated presentation profile.
        brain: Optional knowledge-brain instance (default loaded from disk).
        minimum: Minimum number of frameworks to return (default 2).

    Returns:
        List of :class:`Framework` objects, each citable.

    Raises:
        FrameworkError: If fewer than ``minimum`` frameworks can be produced.
    """
    brain = brain or KnowledgeBrain()
    names = _framework_names_for(profile)
    frameworks = [build_framework(name, brain) for name in names]
    frameworks = _dedupe_frameworks(frameworks)
    if len(frameworks) < minimum:
        raise FrameworkError(
            f"Only {len(frameworks)} frameworks selected; need at least {minimum}",
            {"selected": [f.name for f in frameworks]},
        )
    return frameworks


def _framework_names_for(profile: Profile) -> list[str]:
    """Map purpose/format to primary + clarity frameworks."""
    purpose = profile.purpose
    format_ = profile.format
    primary: list[str] = []
    clarity = "Cognitive load & signposting"

    if purpose is Purpose.PERSUADE:
        primary.append("Monroe's Motivated Sequence")
        primary.append("Aristotle's ethos/pathos/logos")
    elif purpose is Purpose.INSPIRE:
        primary.append("Storytelling arc")
        primary.append("Aristotle's ethos/pathos/logos")
    elif purpose is Purpose.INFORM:
        if format_ in (Format.PITCH, Format.KEYNOTE):
            primary.append("Minto Pyramid Principle")
        else:
            primary.append("Minto Pyramid Principle")
            primary.append("Storytelling arc")

    # Format-specific overrides/additions.
    if format_ is Format.PITCH:
        if "Minto Pyramid Principle" not in primary:
            primary.insert(0, "Minto Pyramid Principle")
    elif format_ is Format.KEYNOTE:
        if "Storytelling arc" not in primary:
            primary.append("Storytelling arc")
    elif format_ is Format.STANDUP:
        primary = ["Cognitive load & signposting"]

    primary.append(clarity)
    return primary


def _dedupe_frameworks(frameworks: list[Framework]) -> list[Framework]:
    seen: set[str] = set()
    out: list[Framework] = []
    for fw in frameworks:
        key = fw.name.lower()
        if key not in seen:
            seen.add(key)
            out.append(fw)
    return out
