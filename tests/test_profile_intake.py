"""Tests for profile intake."""
from __future__ import annotations

import pytest

from communication_presentation_coach.errors import IntakeError
from communication_presentation_coach.models import Format, Purpose
from communication_presentation_coach.profile_intake import intake


def test_intake_success() -> None:
    profile = intake(
        audience="engineers",
        purpose="inform",
        format="keynote",
        time_minutes=20,
        script="Hello world.",
        notes="notes",
    )
    assert profile.audience == "engineers"
    assert profile.purpose is Purpose.INFORM
    assert profile.format is Format.KEYNOTE
    assert profile.time_minutes == 20
    assert profile.has_script


def test_intake_missing_audience() -> None:
    with pytest.raises(IntakeError) as exc:
        intake(audience="", purpose="inform", format="keynote", time_minutes=20)
    assert "audience" in str(exc.value)


def test_intake_invalid_purpose() -> None:
    with pytest.raises(IntakeError) as exc:
        intake(audience="x", purpose="entertain", format="keynote", time_minutes=20)
    assert "purpose" in str(exc.value)


def test_intake_invalid_format() -> None:
    with pytest.raises(IntakeError) as exc:
        intake(audience="x", purpose="inform", format="webinar", time_minutes=20)
    assert "format" in str(exc.value)


def test_intake_zero_time() -> None:
    with pytest.raises(IntakeError) as exc:
        intake(audience="x", purpose="inform", format="keynote", time_minutes=0)
    assert "time_minutes" in str(exc.value)


def test_intake_no_script() -> None:
    profile = intake(audience="x", purpose="inform", format="keynote", time_minutes=20)
    assert not profile.has_script
