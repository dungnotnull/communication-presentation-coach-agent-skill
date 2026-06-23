"""Domain-specific exceptions for the communication coach harness."""
from __future__ import annotations


class CoachError(Exception):
    """Base exception for all coach errors."""

    def __init__(self, message: str, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class IntakeError(CoachError):
    """Raised when required intake fields are missing or invalid."""


class FrameworkError(CoachError):
    """Raised when framework selection cannot produce a valid set."""


class ScoringError(CoachError):
    """Raised when scoring fails or produces no evidence."""


class RoadmapError(CoachError):
    """Raised when roadmap generation cannot address a weakness."""


class BrainError(CoachError):
    """Raised when the knowledge brain is unreadable or malformed."""
