"""Main harness — end-to-end coaching pipeline."""
from __future__ import annotations

from communication_presentation_coach.brain import KnowledgeBrain
from communication_presentation_coach.framework_selector import select_frameworks
from communication_presentation_coach.models import CoachingReport, Profile, Weakness
from communication_presentation_coach.output import render_markdown
from communication_presentation_coach.profile_intake import intake
from communication_presentation_coach.roadmap import build_roadmap
from communication_presentation_coach.scoring_engine import score_talk


def run_coaching_pipeline(
    audience: str,
    purpose: str,
    format: str,
    time_minutes: int,
    script: str = "",
    notes: str = "",
    offline: bool = False,
    brain_path: str | None = None,
) -> CoachingReport:
    """Run the full intake → framework → score → roadmap pipeline.

    Args:
        audience: Audience description.
        purpose: inform/persuade/inspire.
        format: keynote/pitch/standup/class/panel.
        time_minutes: Positive time limit.
        script: Talk script or transcript.
        notes: Optional notes.
        offline: If True, flag that external lookups were skipped.
        brain_path: Optional override for SECOND-KNOWLEDGE-BRAIN.md path.

    Returns:
        Synthesized :class:`CoachingReport`.
    """
    profile = intake(audience, purpose, format, time_minutes, script, notes)
    brain = KnowledgeBrain(brain_path)
    frameworks = select_frameworks(profile, brain)
    scores = score_talk(profile, frameworks, offline=offline)
    roadmap = build_roadmap(profile, scores, frameworks, offline=offline)

    strengths = _derive_strengths(scores)
    weaknesses = _identify_weaknesses(scores)
    sources = brain.citations_for([f.name for f in frameworks])

    return CoachingReport(
        profile=profile,
        frameworks=list(frameworks),
        scores=scores,
        strengths=strengths,
        weaknesses=weaknesses,
        roadmap=roadmap,
        offline=offline,
        sources=sources,
    )


def _derive_strengths(scores) -> list[str]:
    """Convert axes scoring ≥70 into strengths."""
    out: list[str] = []
    for s in scores.all_axes:
        if s.score >= 70:
            out.append(f"{s.axis.value.title()} ({s.score}) is a strength.")
    if not out:
        out.append("Talk has no clear structural or delivery strengths yet; prioritize clarity first.")
    return out


def _identify_weaknesses(scores) -> list[Weakness]:
    """Derive report-level weaknesses from axis scores."""
    out: list[Weakness] = []
    for s in scores.all_axes:
        if s.score < 40.0:
            severity = "high"
        elif s.score < 60.0:
            severity = "medium"
        else:
            continue
        out.append(
            Weakness(
                axis=s.axis,
                description=f"{s.axis.value.title()} score {s.score} needs improvement.",
                severity=severity,
                evidence=s.evidence[:2],
            )
        )
    return out


def main():
    """CLI entrypoint for the harness."""
    import argparse

    parser = argparse.ArgumentParser(description="Communication & Presentation Coach")
    parser.add_argument("--audience", required=True, help="Audience description")
    parser.add_argument("--purpose", required=True, choices=["inform", "persuade", "inspire"])
    parser.add_argument("--format", required=True, choices=["keynote", "pitch", "standup", "class", "panel"])
    parser.add_argument("--time", type=int, required=True, dest="time_minutes", help="Time limit in minutes")
    parser.add_argument("--script", default="", help="Path to script file; use - for stdin")
    parser.add_argument("--offline", action="store_true", help="Skip external knowledge lookups")
    args = parser.parse_args()

    script = ""
    if args.script:
        if args.script == "-":
            import sys
            script = sys.stdin.read()
        else:
            import pathlib
            script = pathlib.Path(args.script).read_text(encoding="utf-8")

    report = run_coaching_pipeline(
        audience=args.audience,
        purpose=args.purpose,
        format=args.format,
        time_minutes=args.time_minutes,
        script=script,
        offline=args.offline,
    )
    print(render_markdown(report))


if __name__ == "__main__":
    main()
