"""Tests for framework selector."""
from __future__ import annotations

import pytest

from communication_presentation_coach.brain import KnowledgeBrain
from communication_presentation_coach.errors import FrameworkError
from communication_presentation_coach.framework_selector import select_frameworks
from communication_presentation_coach.models import Format, Profile, Purpose


def test_select_for_persuasive_pitch() -> None:
    profile = Profile(
        audience="investors", purpose=Purpose.PERSUADE, format=Format.PITCH, time_minutes=5, script="x"
    )
    frameworks = select_frameworks(profile)
    names = {f.name.lower() for f in frameworks}
    assert "monroe's motivated sequence" in names
    assert "aristotle's ethos/pathos/logos" in names
    assert "cognitive load & signposting" in names
    assert len(frameworks) >= 2


def test_select_for_inspire_keynote() -> None:
    profile = Profile(
        audience="students", purpose=Purpose.INSPIRE, format=Format.KEYNOTE, time_minutes=20, script="x"
    )
    frameworks = select_frameworks(profile)
    names = {f.name.lower() for f in frameworks}
    assert "storytelling arc" in names
    assert len(frameworks) >= 2


def test_select_for_inform_class() -> None:
    profile = Profile(
        audience="students", purpose=Purpose.INFORM, format=Format.CLASS, time_minutes=45, script="x"
    )
    frameworks = select_frameworks(profile)
    names = {f.name.lower() for f in frameworks}
    assert "minto pyramid principle" in names
    assert "cognitive load & signposting" in names


def test_citations_drawn_from_brain(tmp_path) -> None:
    brain_path = tmp_path / "brain.md"
    brain_path.write_text("## Frameworks\n- **Minto Pyramid Principle**: answer first.\n")
    brain = KnowledgeBrain(brain_path)
    profile = Profile(
        audience="x", purpose=Purpose.INFORM, format=Format.PITCH, time_minutes=5, script="x"
    )
    frameworks = select_frameworks(profile, brain)
    assert any("answer first" in f.description.lower() for f in frameworks)


def test_minimum_gate_enforced(monkeypatch) -> None:
    profile = Profile(
        audience="x", purpose=Purpose.INFORM, format=Format.STANDUP, time_minutes=1, script="x"
    )
    # Standup only selects the clarity framework, so minimum=2 should fail.
    with pytest.raises(FrameworkError):
        select_frameworks(profile, minimum=2)
