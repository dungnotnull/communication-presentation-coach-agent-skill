"""Improvement roadmap — convert scores into a stronger talk and drills."""
from __future__ import annotations

import re
from typing import Sequence

from communication_presentation_coach.errors import RoadmapError
from communication_presentation_coach.models import (
    Axis,
    AxisScores,
    Drill,
    Framework,
    Profile,
    Rewrite,
    Roadmap,
    Weakness,
)
from communication_presentation_coach.templates import (
    format_outline_template,
    minutes_to_word_count,
)


# Thresholds.
WEAK_THRESHOLD = 60.0
SEVERE_THRESHOLD = 40.0


def build_roadmap(
    profile: Profile,
    scores: AxisScores,
    frameworks: Sequence[Framework],
    offline: bool = False,
) -> Roadmap:
    """Generate a framework-based outline, passage rewrites, and delivery drills.

    Every identified weakness receives at least one fix or drill.

    Args:
        profile: Validated profile.
        scores: Axis scores with evidence.
        frameworks: Selected frameworks.
        offline: Whether offline mode should be flagged.

    Returns:
        :class:`Roadmap`.

    Raises:
        RoadmapError: If a weakness cannot be mapped to a fix.
    """
    weaknesses = _identify_weaknesses(scores)
    outline = format_outline_template(profile, frameworks)
    rewrites = _generate_rewrites(profile.script or profile.notes or "", weaknesses, scores)
    drills = _generate_drills(weaknesses)

    # Validation gate: every weakness addressed.
    addressed = {w.axis for w in weaknesses}
    covered = {r.axis for r in rewrites} | {d.axis for d in drills}
    unaddressed = addressed - covered
    if unaddressed:
        raise RoadmapError(
            f"Weaknesses unaddressed for axes: {unaddressed}",
            {"unaddressed": list(unaddressed)},
        )

    return Roadmap(
        outline=outline,
        rewrites=rewrites,
        drills=drills,
        time_minutes=profile.time_minutes,
        offline=offline,
    )


def _identify_weaknesses(scores: AxisScores) -> list[Weakness]:
    weaknesses: list[Weakness] = []
    for score in scores.all_axes:
        if score.score < SEVERE_THRESHOLD:
            severity = "high"
        elif score.score < WEAK_THRESHOLD:
            severity = "medium"
        else:
            continue
        evidence = score.evidence[:2] if score.evidence else []
        weaknesses.append(
            Weakness(
                axis=score.axis,
                description=_weakness_description(score.axis, score.score),
                severity=severity,
                evidence=evidence,
            )
        )
    return weaknesses


def _weakness_description(axis: Axis, score: float) -> str:
    descriptions = {
        Axis.STRUCTURE: f"Structure/flow score {score} lacks signposting, hook, or close.",
        Axis.PERSUASION: f"Persuasion score {score} shows weak ethos/pathos/logos balance.",
        Axis.CLARITY: f"Clarity score {score}: long sentences, jargon, or hedges detected.",
        Axis.DELIVERY: f"Delivery score {score}: observable filler/pacing issues in text.",
    }
    return descriptions[axis]


def _generate_rewrites(
    script: str,
    weaknesses: Sequence[Weakness],
    scores: AxisScores,
) -> list[Rewrite]:
    if not script.strip():
        return []

    rewrites: list[Rewrite] = []
    weak_axes = {w.axis for w in weaknesses}

    # Structure rewrite: add signposting to the opening paragraph.
    if Axis.STRUCTURE in weak_axes:
        paragraphs = [p for p in script.split("\n\n") if p.strip()]
        if paragraphs:
            before = paragraphs[0][:180]
            after = _add_signposting_opening(paragraphs[0])
            rewrites.append(
                Rewrite(
                    before=before,
                    after=after,
                    rationale="Add explicit signposting and preview to improve structure.",
                    axis=Axis.STRUCTURE,
                )
            )

    # Persuasion rewrite: insert a credibility + emotional beat.
    if Axis.PERSUASION in weak_axes:
        sentences = re.split(r"(?<=[.!?])\s+", script)
        if sentences:
            before = sentences[0][:180]
            after = _add_persuasion_beat(sentences[0])
            rewrites.append(
                Rewrite(
                    before=before,
                    after=after,
                    rationale="Add ethos/pathos balance to strengthen persuasion.",
                    axis=Axis.PERSUASION,
                )
            )

    # Clarity rewrite: simplify the longest sentence and remove hedges.
    if Axis.CLARITY in weak_axes:
        sentences = re.split(r"(?<=[.!?])\s+", script)
        long = max(sentences, key=lambda s: len(s.split()), default="")
        if long:
            before = long[:220]
            after = _simplify_sentence(long)
            rewrites.append(
                Rewrite(
                    before=before,
                    after=after,
                    rationale="Shorten sentence and remove hedges for clarity.",
                    axis=Axis.CLARITY,
                )
            )

    # Delivery rewrite: remove filler words from a passage.
    if Axis.DELIVERY in weak_axes:
        cleaned = _remove_fillers(script[:300])
        if cleaned != script[:300]:
            rewrites.append(
                Rewrite(
                    before=script[:300],
                    after=cleaned,
                    rationale="Remove observable filler words to tighten delivery.",
                    axis=Axis.DELIVERY,
                )
            )

    return rewrites


def _add_signposting_opening(paragraph: str) -> str:
    clean = paragraph.strip()
    if clean.lower().startswith("today") or clean.lower().startswith("in this"):
        return clean
    return (
        "Today I want to share three things: the problem we face, the solution we built, "
        f"and the one action you can take. {clean}"
    )


def _add_persuasion_beat(sentence: str) -> str:
    clean = sentence.strip()
    if any(w in clean.lower() for w in {"i have", "we have", "experience"}):
        return clean
    return (
        f"Having worked on this for years, I believe this matters deeply. {clean} "
        "Let me show you the data, and then tell you why I care."
    )


def _simplify_sentence(sentence: str) -> str:
    # Remove common hedge/filler words and split on conjunctions.
    text = sentence.strip()
    replacements = {
        r"\b(sort of|kind of|basically|actually|literally)\b": "",
        r"\s+,": ",",
        r"\s+": " ",
    }
    for pattern, repl in replacements.items():
        text = re.sub(pattern, repl, text, flags=re.IGNORECASE).strip()
    # Split a long sentence at a comma/and if present.
    if len(text.split()) > 20:
        for split_word in [", and ", ", but ", ", so ", ", which "]:
            if split_word in text:
                parts = text.split(split_word, 1)
                return f"{parts[0].strip()}. {parts[1].strip().capitalize()}."
    return text


def _remove_fillers(text: str) -> str:
    fillers = ["um", "uh", "like", "you know", "so", "actually", "basically", "literally"]
    result = text
    for f in fillers:
        result = re.sub(rf"\b{re.escape(f)}\b", "", result, flags=re.IGNORECASE)
    # Clean double spaces and stray punctuation.
    result = re.sub(r"\s+", " ", result).strip()
    result = re.sub(r" ,", ",", result)
    return result


def _generate_drills(weaknesses: Sequence[Weakness]) -> list[Drill]:
    weak_axes = {w.axis for w in weaknesses}
    if not weak_axes:
        # Provide a maintenance drill when no weaknesses exist.
        return [
            Drill(
                title="Maintenance read-through",
                description="Record a full read-through and verify all signposts land cleanly.",
                axis=Axis.DELIVERY,
                effort="low",
                impact="medium",
                frequency="once before the talk",
            )
        ]

    drill_bank: dict[Axis, Drill] = {
        Axis.STRUCTURE: Drill(
            title="Signpost sprint",
            description=(
                "Deliver the talk with only the signposting words aloud: 'First... Next... "
                "Therefore...' Verify each transition is audible and distinct."
            ),
            axis=Axis.STRUCTURE,
            effort="medium",
            impact="high",
            frequency="3 runs before the talk",
        ),
        Axis.PERSUASION: Drill(
            title="Rhetorical balance check",
            description=(
                "Label every major claim with E/P/L (ethos/pathos/logos). If one label is missing, "
                "add a sentence that supplies it."
            ),
            axis=Axis.PERSUASION,
            effort="medium",
            impact="high",
            frequency="twice this week",
        ),
        Axis.CLARITY: Drill(
            title="Plain-language rewrite",
            description=(
                "Pick the three most technical sentences. Rewrite each for a 12-year-old, "
                "then reinsert only terms the audience truly needs."
            ),
            axis=Axis.CLARITY,
            effort="high",
            impact="high",
            frequency="daily for three days",
        ),
        Axis.DELIVERY: Drill(
            title="Filler-word audit",
            description=(
                "Read the script aloud and clap every time you catch an 'um/uh/like'. Replace each "
                "with a deliberate pause."
            ),
            axis=Axis.DELIVERY,
            effort="low",
            impact="medium",
            frequency="daily for one week",
        ),
    }
    return [drill_bank[axis] for axis in weak_axes]
