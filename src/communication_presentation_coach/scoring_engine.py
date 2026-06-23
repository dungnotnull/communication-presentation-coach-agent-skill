"""Scoring engine — produce evidence-cited axis scores.

The engine uses deterministic, explainable heuristics grounded in the selected
frameworks. It never invents delivery cues that are not observable in the script.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Sequence

from communication_presentation_coach.errors import ScoringError
from communication_presentation_coach.models import (
    AXIS_WEIGHTS,
    Axis,
    AxisScore,
    AxisScores,
    Evidence,
    Framework,
    Profile,
)


# Observable text-only delivery cues.
FILLER_WORDS = {
    "um", "uh", "like", "you know", "so", "actually", "basically", "literally",
    "sort of", "kind of", "i mean", "well",
}
HEDGE_WORDS = {
    "maybe", "perhaps", "sort of", "kind of", "somewhat", "fairly", "quite",
    "really", "very", "just", "basically", "probably", "arguably",
}
SIGNPOST_WORDS = {
    "first", "second", "third", "next", "then", "finally", "in conclusion",
    "to summarize", "in summary", "let me", "now", "so", "because", "therefore",
    "for example", "for instance", "in other words", "on the one hand",
    "on the other hand", "however", "but", "moreover", "furthermore",
}
ETHOS_MARKERS = {
    "i have", "we have", "our team", "my experience", "i've spent", "we've built",
    "trust", "credibility", "reputation", "expert", "leading", "award", "published",
    "research", "years of", "founder", "ceo", "professor", "doctor", "phd",
}
PATHOS_MARKERS = {
    "imagine", "you", "your", "story", "heart", "dream", "fear", "hope",
    "struggle", "journey", "together", "we can", "change", "believe", "feel",
    "inspired", "passion", "purpose", "why",
}
LOGOS_MARKERS = {
    "data", "study", "research", "percent", "%", "number", " because", "therefore",
    "thus", "as a result", "evidence", "fact", "analysis", "survey", "report",
    "cost", "revenue", "growth", "metric", "roi", "statistics",
}


def score_talk(
    profile: Profile,
    frameworks: Sequence[Framework],
    offline: bool = False,
) -> AxisScores:
    """Score a talk on the four axes with specific quoted evidence.

    Args:
        profile: Validated profile with script or notes.
        frameworks: Selected frameworks (used for expectations, not scoring weights).
        offline: Whether external sources were unavailable; surfaced in notes only.

    Returns:
        :class:`AxisScores` with evidence for every axis.

    Raises:
        ScoringError: If no script/notes are available to score.
    """
    text = (profile.script or profile.notes or "").strip()
    if not text:
        raise ScoringError(
            "No script or notes available. Provide a draft to score.",
            {"profile": profile.audience},
        )

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    sentences = _sentences(text)

    structure = _score_structure(text, paragraphs, sentences, frameworks)
    persuasion = _score_persuasion(text, sentences, frameworks)
    clarity = _score_clarity(text, sentences)
    delivery = _score_delivery(text, sentences)

    if offline:
        structure = _note_offline(structure)
        persuasion = _note_offline(persuasion)
        clarity = _note_offline(clarity)
        delivery = _note_offline(delivery)

    return AxisScores(structure=structure, persuasion=persuasion, clarity=clarity, delivery=delivery)


def _sentences(text: str) -> list[str]:
    """Simple sentence tokenizer; good enough for script analysis."""
    text = re.sub(r"\.{3,}", ".", text)  # ellipses as pause punctuation
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def _note_offline(score: AxisScore) -> AxisScore:
    note = score.note
    if note:
        note += " (Offline mode: scoring used local heuristics only.)"
    else:
        note = "Offline mode: scoring used local heuristics only."
    return AxisScore(
        axis=score.axis,
        score=score.score,
        weight=score.weight,
        evidence=score.evidence,
        note=note,
    )


def _score_structure(
    text: str,
    paragraphs: list[str],
    sentences: list[str],
    frameworks: Sequence[Framework],
) -> AxisScore:
    evidence: list[Evidence] = []
    score = 50.0

    # Signposting.
    lower = text.lower()
    found_signposts = [w for w in SIGNPOST_WORDS if re.search(rf"\b{re.escape(w)}\b", lower)]
    if found_signposts:
        score += 15
        evidence.append(
            Evidence(
                quote=found_signposts[0],
                observation=f"Found {len(found_signposts)} signposting marker(s); structure is guided.",
            )
        )
    else:
        score -= 15
        evidence.append(
            Evidence(
                quote=sentences[0][:120] if sentences else text[:120],
                observation="No signposting words detected; transitions may feel abrupt.",
            )
        )

    # Opening hook.
    first_para = paragraphs[0] if paragraphs else text[:300]
    hook_words = {"imagine", "what if", "picture", "story", "today", "years ago", "meet"}
    if any(w in first_para.lower() for w in hook_words):
        score += 10
        evidence.append(Evidence(quote=first_para[:120], observation="Opening contains a hook-like device."))
    else:
        score -= 10
        evidence.append(Evidence(quote=first_para[:120], observation="Opening lacks a clear hook or tension."))

    # Closing action.
    last_para = paragraphs[-1] if paragraphs else text[-300:]
    closing_words = {"conclusion", "summary", "call", "join", "act", "next", "thank you", "ask"}
    if any(w in last_para.lower() for w in closing_words):
        score += 10
        evidence.append(Evidence(quote=last_para[:120], observation="Closing signals resolution or call to action."))
    else:
        score -= 10
        evidence.append(Evidence(quote=last_para[:120], observation="Closing does not clearly resolve or call to action."))

    # Paragraph balance (meandering?).
    if paragraphs:
        avg_len = sum(len(p) for p in paragraphs) / len(paragraphs)
        if avg_len > 350:
            score -= 10
            evidence.append(
                Evidence(
                    quote=paragraphs[0][:80],
                    observation=f"Paragraphs are long (avg {avg_len:.0f} chars); consider chunking for flow.",
                )
            )
        else:
            score += 5

    # Framework-specific checks.
    framework_names = {f.name.lower() for f in frameworks}
    if "minto" in framework_names:
        # Look for answer-first pattern: ask/answer in first sentence.
        if re.search(r"\b(ask|answer|recommend|propose|conclusion|we should|i recommend)\b", sentences[0].lower()):
            score += 10
            evidence.append(Evidence(quote=sentences[0][:120], observation="Minto-style answer-first opening detected."))
        else:
            score -= 5
            evidence.append(Evidence(quote=sentences[0][:120], observation="Minto answer-first pattern not obvious."))
    if "monroe" in framework_names:
        steps = ["attention", "need", "satisfaction", "visualization", "action"]
        found_steps = [s for s in steps if re.search(rf"\b{s}\b", lower)]
        if len(found_steps) >= 2:
            score += 10
            evidence.append(Evidence(quote=found_steps[0], observation=f"Monroe sequence markers found ({', '.join(found_steps)})."))
        else:
            score -= 5
            evidence.append(Evidence(quote=sentences[0][:120], observation="Monroe sequence markers are sparse."))
    if "storytelling" in framework_names:
        arc_words = ["hook", "tension", "challenge", "problem", "turning", "resolution", "lesson"]
        found = [w for w in arc_words if re.search(rf"\b{w}\b", lower)]
        if len(found) >= 2:
            score += 10
            evidence.append(Evidence(quote=found[0], observation=f"Storytelling arc signals present ({', '.join(found)})."))

    score = max(0.0, min(100.0, score))
    return AxisScore(
        axis=Axis.STRUCTURE,
        score=round(score, 1),
        weight=AXIS_WEIGHTS[Axis.STRUCTURE],
        evidence=evidence,
        note="Framework-aware structural scoring with signposting, hook, and close checks.",
    )


def _score_persuasion(
    text: str,
    sentences: list[str],
    frameworks: Sequence[Framework],
) -> AxisScore:
    lower = text.lower()
    evidence: list[Evidence] = []

    ethos_hits = sum(1 for m in ETHOS_MARKERS if re.search(rf"\b{re.escape(m)}\b", lower))
    pathos_hits = sum(1 for m in PATHOS_MARKERS if re.search(rf"\b{re.escape(m)}\b", lower))
    logos_hits = sum(1 for m in LOGOS_MARKERS if re.search(rf"\b{re.escape(m)}\b", lower))

    score = 50.0
    total = ethos_hits + pathos_hits + logos_hits
    if total == 0:
        score -= 25
        evidence.append(
            Evidence(quote=sentences[0][:120] if sentences else text[:120], observation="No ethos/pathos/logos markers found.")
        )
    else:
        # Reward balance; penalize over-reliance on one appeal.
        values = [ethos_hits, pathos_hits, logos_hits]
        if max(values) > 0:
            balance = min(values) / max(values)
            score += 20 * balance
            if balance < 0.2:
                score -= 15
                evidence.append(
                    Evidence(
                        quote=_first_match(lower, ETHOS_MARKERS | PATHOS_MARKERS | LOGOS_MARKERS) or text[:120],
                        observation="Rhetorical appeals are imbalanced; one mode dominates.",
                    )
                )
            else:
                evidence.append(
                    Evidence(
                        quote=_first_match(lower, ETHOS_MARKERS | PATHOS_MARKERS | LOGOS_MARKERS) or text[:120],
                        observation="Rhetorical balance across ethos/pathos/logos is reasonable.",
                    )
                )

    if ethos_hits:
        score += 5
        evidence.append(Evidence(quote=_first_match(lower, ETHOS_MARKERS) or "", observation=f"Ethos markers ({ethos_hits}) establish credibility."))
    else:
        score -= 10
        evidence.append(Evidence(quote=sentences[0][:120], observation="No credibility (ethos) markers detected."))

    if pathos_hits:
        score += 5
        evidence.append(Evidence(quote=_first_match(lower, PATHOS_MARKERS) or "", observation=f"Pathos markers ({pathos_hits}) engage emotion."))
    else:
        score -= 10
        evidence.append(Evidence(quote=sentences[0][:120], observation="No emotional (pathos) appeal detected."))

    if logos_hits:
        score += 5
        evidence.append(Evidence(quote=_first_match(lower, LOGOS_MARKERS) or "", observation=f"Logos markers ({logos_hits}) support reasoning."))
    else:
        score -= 5
        evidence.append(Evidence(quote=sentences[0][:120], observation="Few logical (logos) markers detected."))

    score = max(0.0, min(100.0, score))
    return AxisScore(
        axis=Axis.PERSUASION,
        score=round(score, 1),
        weight=AXIS_WEIGHTS[Axis.PERSUASION],
        evidence=evidence,
        note="Evidence-based persuasion balance across ethos/pathos/logos.",
    )


def _score_clarity(text: str, sentences: list[str]) -> AxisScore:
    evidence: list[Evidence] = []
    score = 60.0

    if not sentences:
        score = 0.0
        evidence.append(Evidence(quote=text[:120], observation="No parseable sentences; clarity cannot be assessed."))
        return AxisScore(axis=Axis.CLARITY, score=score, weight=AXIS_WEIGHTS[Axis.CLARITY], evidence=evidence)

    # Sentence length.
    lengths = [len(s.split()) for s in sentences]
    avg_len = sum(lengths) / len(lengths)
    long_sentences = [s for s in sentences if len(s.split()) > 25]
    if avg_len > 22:
        score -= 15
        evidence.append(
            Evidence(
                quote=long_sentences[0][:120] if long_sentences else sentences[0][:120],
                observation=f"Average sentence length {avg_len:.1f} words; long sentences hurt clarity.",
            )
        )
    elif avg_len < 14:
        score += 10
        evidence.append(Evidence(quote=sentences[0][:120], observation=f"Short average sentence length ({avg_len:.1f}) supports clarity."))
    else:
        score += 5

    # Acronyms/jargon density.
    acronyms = re.findall(r"\b[A-Z]{2,5}\b", text)
    jargon_ratio = len(acronyms) / max(len(text.split()), 1)
    if jargon_ratio > 0.05:
        score -= 15
        evidence.append(
            Evidence(
                quote=" ".join(acronyms[:3]),
                observation=f"Acronym density {jargon_ratio:.1%} is high for general audiences; define or replace.",
            )
        )
    elif acronyms:
        score -= 5
        evidence.append(Evidence(quote=" ".join(acronyms[:3]), observation="Acronyms present; ensure they are defined."))
    else:
        score += 5

    # Filler / hedge words.
    hedge_count = sum(len(re.findall(rf"\b{re.escape(w)}\b", text.lower())) for w in HEDGE_WORDS)
    if hedge_count > 3:
        score -= 10
        evidence.append(
            Evidence(
                quote=_first_match(text.lower(), HEDGE_WORDS) or text[:120],
                observation=f"{hedge_count} hedge/filler words weaken certainty; trim them.",
            )
        )
    elif hedge_count:
        score -= 3

    # Readability proxy: Flesch Reading Ease (approximate).
    total_words = sum(lengths)
    total_sentences = len(sentences)
    total_syllables = _estimate_syllables(text)
    if total_sentences > 0 and total_words > 0:
        flesch = 206.835 - 1.015 * (total_words / total_sentences) - 84.6 * (total_syllables / total_words)
        if flesch < 30:
            score -= 10
            evidence.append(Evidence(quote=sentences[0][:120], observation=f"Flesch Reading Ease {flesch:.1f}; very difficult."))
        elif flesch > 60:
            score += 5
            evidence.append(Evidence(quote=sentences[0][:120], observation=f"Flesch Reading Ease {flesch:.1f}; readable."))

    score = max(0.0, min(100.0, score))
    return AxisScore(
        axis=Axis.CLARITY,
        score=round(score, 1),
        weight=AXIS_WEIGHTS[Axis.CLARITY],
        evidence=evidence,
        note="Clarity from sentence length, jargon, hedges, and readability proxy.",
    )


def _score_delivery(text: str, sentences: list[str]) -> AxisScore:
    """Delivery scoring limited to observable text cues only.

    Observable cues: filler words, punctuation density (pause proxies),
    parenthetical stage directions, all-caps emphasis, sentence length variation.
    No claims about tone, body language, eye contact, or vocal fry.
    """
    evidence: list[Evidence] = []
    score = 60.0

    # Filler words.
    lower = text.lower()
    filler_counts = Counter()
    for w in FILLER_WORDS:
        filler_counts[w] = len(re.findall(rf"\b{re.escape(w)}\b", lower))
    total_fillers = sum(filler_counts.values())
    if total_fillers:
        score -= min(30, total_fillers * 5)
        most_common = filler_counts.most_common(1)[0][0]
        evidence.append(
            Evidence(
                quote=most_common,
                observation=f"{total_fillers} observable filler word(s) in text; mark for reduction.",
            )
        )
    else:
        score += 10
        evidence.append(Evidence(quote=sentences[0][:120] if sentences else text[:120], observation="No filler words observed in script."))

    # Stage directions (parentheses/brackets) — explicit delivery notes.
    stage_dirs = re.findall(r"[\[(]([^\])]+)[\])]", text)
    if stage_dirs:
        score += 5
        evidence.append(
            Evidence(
                quote=stage_dirs[0][:80],
                observation=f"{len(stage_dirs)} explicit stage direction(s) observed; speaker controls delivery cues.",
            )
        )

    # Punctuation density (commas, dashes, semicolons) as pause cue.
    pause_marks = len(re.findall(r"[,;—–-]", text))
    word_count = max(len(text.split()), 1)
    pause_ratio = pause_marks / word_count
    if pause_ratio > 0.15:
        score -= 5
        evidence.append(
            Evidence(
                quote=sentences[0][:120],
                observation=f"High punctuation density ({pause_ratio:.1%}) suggests many pauses; check pacing.",
            )
        )
    elif pause_ratio > 0.08:
        score += 5
        evidence.append(
            Evidence(
                quote=sentences[0][:120],
                observation=f"Moderate punctuation density ({pause_ratio:.1%}) supports pacing cues.",
            )
        )

    # Sentence length variation = pacing proxy.
    if len(sentences) >= 3:
        lengths = [len(s.split()) for s in sentences]
        variation = max(lengths) - min(lengths)
        if variation < 3:
            score -= 10
            evidence.append(
                Evidence(
                    quote=sentences[0][:80],
                    observation="Little sentence-length variation; pacing may feel monotonous.",
                )
            )
        else:
            score += 5

    # Limitation note.
    evidence.append(
        Evidence(
            quote="",
            observation="Delivery assessment limited to observable cues in text/notes; no invented body-language claims.",
        )
    )

    score = max(0.0, min(100.0, score))
    return AxisScore(
        axis=Axis.DELIVERY,
        score=round(score, 1),
        weight=AXIS_WEIGHTS[Axis.DELIVERY],
        evidence=evidence,
        note="Observable delivery cues only: fillers, stage directions, punctuation, sentence variation.",
    )


def _first_match(text: str, words: set[str]) -> str | None:
    """Return the first sentence/line containing any word from a set."""
    for sentence in text.split("."):
        for w in words:
            if re.search(rf"\b{re.escape(w)}\b", sentence):
                return sentence.strip()[:120]
    return None


def _estimate_syllables(text: str) -> int:
    """Crude English syllable estimator for readability proxy."""
    text = text.lower()
    text = re.sub(r"[^a-z ]", "", text)
    total = 0
    for word in text.split():
        vowels = len(re.findall(r"[aeiouy]+", word))
        if word.endswith("e"):
            vowels = max(1, vowels - 1)
        total += max(1, vowels)
    return total
