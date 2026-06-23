"""Profile intake — capture and validate the rhetorical situation."""
from __future__ import annotations

from communication_presentation_coach.errors import IntakeError
from communication_presentation_coach.models import Format, Profile, Purpose


def intake(
    audience: str,
    purpose: str,
    format: str,
    time_minutes: int,
    script: str = "",
    notes: str = "",
) -> Profile:
    """Validate and return a presentation profile.

    Args:
        audience: Description of the audience (required).
        purpose: One of ``inform``, ``persuade``, ``inspire`` (required).
        format: One of ``keynote``, ``pitch``, ``standup``, ``class``, ``panel``.
        time_minutes: Positive time limit in minutes.
        script: Full talk script, transcript, or bullet outline.
        notes: Optional speaker notes or context.

    Returns:
        A validated :class:`Profile`.

    Raises:
        IntakeError: If required fields are missing or invalid.
    """
    missing: list[str] = []
    if not audience or not audience.strip():
        missing.append("audience")

    purpose_enum = _parse_enum(purpose, Purpose, "purpose", missing)
    format_enum = _parse_enum(format, Format, "format", missing)

    if missing:
        raise IntakeError(
            "Required intake fields missing or invalid: " + ", ".join(missing),
            {"missing": missing},
        )
    if time_minutes <= 0:
        raise IntakeError(
            "time_minutes must be a positive integer",
            {"time_minutes": time_minutes},
        )

    assert purpose_enum is not None and format_enum is not None
    return Profile(
        audience=audience.strip(),
        purpose=purpose_enum,
        format=format_enum,
        time_minutes=int(time_minutes),
        script=script or "",
        notes=notes or "",
    )


def _parse_enum(value: str, enum_cls: type, field_name: str, errors: list[str]):
    """Parse a string into an enum value, collecting errors for missing values."""
    if not value or not value.strip():
        errors.append(field_name)
        return None
    try:
        return enum_cls(value.lower().strip())
    except ValueError:
        errors.append(field_name)
        return None
