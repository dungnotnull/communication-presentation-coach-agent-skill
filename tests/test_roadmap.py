"""Tests for roadmap generation."""
from __future__ import annotations

from communication_presentation_coach.models import Axis, Format, Profile, Purpose
from communication_presentation_coach.roadmap import build_roadmap
from communication_presentation_coach.scoring_engine import score_talk


def test_roadmap_addresses_all_weaknesses(sample_pitch_profile) -> None:
    frameworks = []
    scores = score_talk(sample_pitch_profile, frameworks=frameworks)
    roadmap = build_roadmap(sample_pitch_profile, scores, frameworks)
    weak_axes = {Axis.STRUCTURE, Axis.PERSUASION, Axis.CLARITY, Axis.DELIVERY}
    addressed = {r.axis for r in roadmap.rewrites} | {d.axis for d in roadmap.drills}
    # At least the axes that are actually weak must be covered.
    actual_weak = {s.axis for s in scores.all_axes if s.score < 60.0}
    assert actual_weak.issubset(addressed), f"Not addressed: {actual_weak - addressed}"


def test_roadmap_has_outline(sample_pitch_profile) -> None:
    scores = score_talk(sample_pitch_profile, frameworks=[])
    roadmap = build_roadmap(sample_pitch_profile, scores, [])
    assert len(roadmap.outline) > 0
    assert roadmap.time_minutes == sample_pitch_profile.time_minutes


def test_roadmap_rewrites_exist_for_weak_axes(jargon_profile) -> None:
    scores = score_talk(jargon_profile, frameworks=[])
    roadmap = build_roadmap(jargon_profile, scores, [])
    if any(s.score < 60.0 for s in scores.all_axes):
        assert roadmap.rewrites or roadmap.drills


def test_roadmap_offline_flag() -> None:
    profile = Profile(
        audience="x",
        purpose=Purpose.INFORM,
        format=Format.KEYNOTE,
        time_minutes=20,
        script="First, next, finally. We did it.",
    )
    scores = score_talk(profile, frameworks=[])
    roadmap = build_roadmap(profile, scores, [], offline=True)
    assert roadmap.offline
