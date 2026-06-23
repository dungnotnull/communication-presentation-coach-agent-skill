"""End-to-end harness tests."""
from __future__ import annotations

from communication_presentation_coach.main import run_coaching_pipeline
from communication_presentation_coach.output import render_markdown


def test_e2e_keynote() -> None:
    report = run_coaching_pipeline(
        audience="tech conference attendees",
        purpose="inform",
        format="keynote",
        time_minutes=20,
        script=(
            "Today I want to talk about AI infrastructure. First, the problem. "
            "Next, the solution. Finally, a call to action. Data shows 70% fail."
        ),
    )
    assert report.profile.audience == "tech conference attendees"
    assert len(report.frameworks) >= 2
    assert report.scores.aggregate > 0
    assert report.roadmap.outline
    markdown = render_markdown(report)
    assert "Axis Scores" in markdown
    assert "Delivery Drills" in markdown


def test_e2e_pitch_buried_ask() -> None:
    report = run_coaching_pipeline(
        audience="Series A investors",
        purpose="persuade",
        format="pitch",
        time_minutes=5,
        script=(
            "We started in 2022. We built a platform. We have customers. "
            "The market is large. We are raising $2M."
        ),
    )
    assert any(f.name == "Minto Pyramid Principle" for f in report.frameworks)
    # Ask should surface early in outline.
    assert any("ask" in item.lower() for item in report.roadmap.outline[:2])


def test_e2e_jargon_heavy() -> None:
    report = run_coaching_pipeline(
        audience="lay audience",
        purpose="inform",
        format="class",
        time_minutes=20,
        script="We use NLP, ML, LLM, SaaS, PaaS, and IaaS. Basically it is arguably scalable.",
    )
    assert report.scores.clarity.score < 60.0
    assert any(r.axis.name == "CLARITY" for r in report.roadmap.rewrites)


def test_e2e_delivery_from_text_only() -> None:
    report = run_coaching_pipeline(
        audience="general public",
        purpose="inspire",
        format="keynote",
        time_minutes=10,
        script="Um, like, I just want to say, you know, we can do this. Imagine a better world.",
    )
    delivery_notes = " ".join(e.observation.lower() for e in report.scores.delivery.evidence)
    assert "observable" in delivery_notes
    assert "filler" in delivery_notes


def test_e2e_offline_flag() -> None:
    report = run_coaching_pipeline(
        audience="students",
        purpose="inform",
        format="class",
        time_minutes=20,
        script="First, we learn. Then we practice. Finally, we present.",
        offline=True,
    )
    assert report.offline
    markdown = render_markdown(report)
    assert "offline" in markdown.lower()
