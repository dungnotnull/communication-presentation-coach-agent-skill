"""Shared test fixtures."""
from __future__ import annotations

import pytest

from communication_presentation_coach.models import Format, Profile, Purpose


@pytest.fixture
def sample_keynote_profile() -> Profile:
    return Profile(
        audience="tech conference attendees",
        purpose=Purpose.INFORM,
        format=Format.KEYNOTE,
        time_minutes=20,
        script=(
            "Today I want to talk about the future of AI infrastructure. "
            "First, we will look at the problem. Then we will see the solution. "
            "Finally, I will ask you to act. Data shows that 70% of projects fail. "
            "Therefore, we need a new approach."
        ),
    )


@pytest.fixture
def sample_pitch_profile() -> Profile:
    return Profile(
        audience="Series A investors",
        purpose=Purpose.PERSUADE,
        format=Format.PITCH,
        time_minutes=5,
        script=(
            "We are building a payment platform. Many SMEs lose hours on invoicing. "
            "Our solution automates the workflow and saves 10 hours per week. "
            "We have 50 paying customers and $20k MRR. Join us in this journey."
        ),
    )


@pytest.fixture
def jargon_profile() -> Profile:
    return Profile(
        audience="lay audience",
        purpose=Purpose.INFORM,
        format=Format.CLASS,
        time_minutes=20,
        script=(
            "The API utilizes NLP, ML, and LLM to deliver ROI via SaaS PaaS IaaS. "
            "Basically, the sort of architecture is arguably very scalable. "
            "You should just leverage the synergy."
        ),
    )
