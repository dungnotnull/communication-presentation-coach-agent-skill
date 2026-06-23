"""Format-specific templates and time-budget helpers.

Provides outlines for pitch, keynote, standup, class, and panel formats, shaped
by the selected frameworks and the talk's time limit.
"""
from __future__ import annotations

from communication_presentation_coach.models import Format, Framework, Profile


WORDS_PER_MINUTE = 130


def minutes_to_word_count(minutes: int) -> int:
    """Approximate word budget for a spoken talk."""
    return int(max(1, minutes) * WORDS_PER_MINUTE)


def format_outline_template(profile: Profile, frameworks: list[Framework]) -> list[str]:
    """Return a framework-aware outline that fits the time budget."""
    budget = minutes_to_word_count(profile.time_minutes)
    primary = frameworks[0].name if frameworks else "Minto Pyramid Principle"
    fmt = profile.format

    if fmt is Format.PITCH:
        return _pitch_outline(budget, primary)
    if fmt is Format.KEYNOTE:
        return _keynote_outline(budget, primary)
    if fmt is Format.STANDUP:
        return _standup_outline(budget)
    if fmt is Format.CLASS:
        return _class_outline(budget, primary)
    if fmt is Format.PANEL:
        return _panel_outline(budget, primary)
    return _inform_outline(profile, budget, primary)


def _pitch_outline(budget: int, primary: str) -> list[str]:
    return [
        f"[0:00â€“0:30] Hook + one-sentence answer-first ask â€” {primary} answer.",
        f"[0:30â€“1:30] Problem + market â€” why this matters now.",
        f"[1:30â€“3:00] Solution â€” demo or proof point; keep under {budget // 6} words.",
        f"[3:00â€“4:00] Traction / evidence (logos).",
        f"[4:00â€“5:00] Team + credibility (ethos).",
        f"[5:00â€“5:30] Concrete ask + next step (action).",
        f"[5:30] Close callback to opening hook.",
    ]


def _keynote_outline(budget: int, primary: str) -> list[str]:
    return [
        f"[0:00â€“2:00] Hook + promise of one insight ({primary}).",
        f"[2:00â€“6:00] Story/tension: the challenge or gap.",
        f"[6:00â€“12:00] Three supporting pillars, each with a signpost.",
        f"[12:00â€“16:00] Proof, examples, or data for each pillar.",
        f"[16:00â€“18:00] Turning point / lesson.",
        f"[18:00â€“19:30] Call to action or commitment.",
        f"[19:30â€“20:00] Callback to hook; final image.",
    ]


def _standup_outline(budget: int) -> list[str]:
    return [
        f"[0:00â€“0:30] Yesterday â€” completed items (1â€“2 bullets, ~{budget // 4} words).",
        f"[0:30â€“1:00] Today â€” planned work (1â€“2 bullets).",
        f"[1:00â€“1:30] Blockers + help needed (cognitive-load lens).",
    ]


def _class_outline(budget: int, primary: str) -> list[str]:
    return [
        f"[0:00â€“2:00] Objective + hook question.",
        f"[2:00â€“8:00] Concept 1 â€” answer first, then support ({primary}).",
        f"[8:00â€“14:00] Concept 2 â€” example + interaction.",
        f"[14:00â€“18:00] Concept 3 â€” apply with audience.",
        f"[18:00â€“19:00] Summary of three takeaways.",
        f"[19:00â€“20:00] Q/A bridge + closing signpost.",
    ]


def _panel_outline(budget: int, primary: str) -> list[str]:
    return [
        f"[0:00â€“1:00] Personal credibility + framing (ethos).",
        f"[1:00â€“3:00] Core stance with one vivid example (pathos/logos).",
        f"[3:00â€“5:00] Rebuttal-ready evidence and concise transition back to moderator.",
    ]


def _inform_outline(profile: Profile, budget: int, primary: str) -> list[str]:
    half = profile.time_minutes // 2
    return [
        f"[0:00â€“1:00] Answer-first summary of what the audience will learn ({primary}).",
        f"[1:00â€“{half}:00] Supporting point 1 with evidence (~{budget // 4} words).",
        f"[{half}:00â€“{profile.time_minutes - 1}:00] Supporting point 2 + point 3 with evidence.",
        f"[Last 1:00] Summary + clear next step.",
    ]
