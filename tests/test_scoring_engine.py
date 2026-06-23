"""Tests for the scoring engine."""
from __future__ import annotations

import pytest

from communication_presentation_coach.errors import ScoringError
from communication_presentation_coach.models import Axis, Format, Profile, Purpose
from communication_presentation_coach.scoring_engine import score_talk


def test_score_all_axes_have_evidence(sample_keynote_profile) -> None:
    scores = score_talk(sample_keynote_profile, frameworks=[])
    for axis_score in scores.all_axes:
        assert axis_score.evidence, f"{axis_score.axis} has no evidence"


def test_score_aggregate_range(sample_keynote_profile) -> None:
    scores = score_talk(sample_keynote_profile, frameworks=[])
    assert 0.0 <= scores.aggregate <= 100.0


def test_structure_score_changes_with_signposting() -> None:
    good = Profile(
        audience="x",
        purpose=Purpose.INFORM,
        format=Format.KEYNOTE,
        time_minutes=20,
        script="First, we did A. Next, we did B. Finally, we did C. In conclusion, act now.",
    )
    bad = Profile(
        audience="x",
        purpose=Purpose.INFORM,
        format=Format.KEYNOTE,
        time_minutes=20,
        script="A happened. B happened. C happened.",
    )
    good_scores = score_talk(good, frameworks=[])
    bad_scores = score_talk(bad, frameworks=[])
    assert good_scores.structure.score > bad_scores.structure.score


def test_persuasion_imbalance_detected() -> None:
    all_logic = Profile(
        audience="x",
        purpose=Purpose.PERSUADE,
        format=Format.PITCH,
        time_minutes=5,
        script="Studies show 90% failure. Because of this, we need X. Therefore, buy X. Data proves it.",
    )
    scores = score_talk(all_logic, frameworks=[])
    assert scores.persuasion.score < 70.0
    assert any("imbalance" in e.observation.lower() for e in scores.persuasion.evidence)


def test_clarity_penalizes_jargon(jargon_profile) -> None:
    scores = score_talk(jargon_profile, frameworks=[])
    assert scores.clarity.score < 60.0
    assert any("acronym" in e.observation.lower() for e in scores.clarity.evidence)


def test_delivery_observable_only(sample_pitch_profile) -> None:
    scores = score_talk(sample_pitch_profile, frameworks=[])
    notes = " ".join(e.observation.lower() for e in scores.delivery.evidence)
    assert "observable" in notes
    assert "body language" not in notes
    assert "tone" not in notes


def test_delivery_limit_note_when_no_recording() -> None:
    text_only = Profile(
        audience="x",
        purpose=Purpose.INFORM,
        format=Format.KEYNOTE,
        time_minutes=20,
        script="This is a script only. Um, like, you know.",
    )
    scores = score_talk(text_only, frameworks=[])
    assert scores.delivery.score < 60.0
    assert any("filler" in e.observation.lower() for e in scores.delivery.evidence)


def test_scoring_error_on_empty_script() -> None:
    empty = Profile(
        audience="x", purpose=Purpose.INFORM, format=Format.KEYNOTE, time_minutes=20, script=""
    )
    with pytest.raises(ScoringError):
        score_talk(empty, frameworks=[])


def test_offline_note_appended() -> None:
    profile = Profile(
        audience="x",
        purpose=Purpose.INFORM,
        format=Format.KEYNOTE,
        time_minutes=20,
        script="First, next, finally. We did it.",
    )
    scores = score_talk(profile, frameworks=[], offline=True)
    assert "offline" in scores.structure.note.lower()
