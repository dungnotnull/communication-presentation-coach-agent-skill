"""Communication & Presentation Coach — production-grade harness.

Analyzes speech/presentation scripts against named rhetoric and structure
frameworks, scores them on four axes, and emits a coaching roadmap.
"""
from __future__ import annotations

__version__ = "0.1.0"
__all__ = [
    "Profile",
    "Framework",
    "AxisScores",
    "Weakness",
    "Rewrite",
    "Drill",
    "CoachingReport",
    "IntakeError",
    "ScoringError",
    "RoadmapError",
    "intake",
    "select_frameworks",
    "score_talk",
    "build_roadmap",
    "run_coaching_pipeline",
]

from communication_presentation_coach.errors import IntakeError, RoadmapError, ScoringError
from communication_presentation_coach.models import (
    AxisScores,
    CoachingReport,
    Drill,
    Framework,
    Profile,
    Rewrite,
    Weakness,
)
from communication_presentation_coach.framework_selector import select_frameworks
from communication_presentation_coach.profile_intake import intake
from communication_presentation_coach.roadmap import build_roadmap
from communication_presentation_coach.scoring_engine import score_talk
from communication_presentation_coach.main import run_coaching_pipeline
