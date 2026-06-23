"""Output renderer — synthesize a coaching report into Markdown."""
from __future__ import annotations

from communication_presentation_coach.models import CoachingReport


def render_markdown(report: CoachingReport) -> str:
    """Render a coaching report as Markdown.

    The format follows the skill contract:

    # Presentation Coaching Report — <talk>
    ## 1. Setup
    ## 2. Axis Scores
    ## 3. Strengths & Weaknesses
    ## 4. Restructure
    ## 5. Passage Rewrites
    ## 6. Delivery Drills
    ## 7. Sources & Currency
    """
    lines: list[str] = []
    talk_name = report.profile.format.value.title()
    lines.append(f"# Presentation Coaching Report — {talk_name}")

    # 1. Setup
    lines.append("## 1. Setup")
    lines.append(f"- **Audience:** {report.profile.audience}")
    lines.append(f"- **Purpose:** {report.profile.purpose.value}")
    lines.append(f"- **Format:** {report.profile.format.value}")
    lines.append(f"- **Time limit:** {report.profile.time_minutes} minutes")
    if report.profile.has_script:
        wc = len(report.profile.script.split())
        lines.append(f"- **Script word count:** {wc}")
    else:
        lines.append("- **Script:** not provided (outline-level coaching)")
    lines.append("- **Frameworks:** " + ", ".join(f.name for f in report.frameworks))
    lines.append("")

    # 2. Axis Scores
    lines.append("## 2. Axis Scores")
    lines.append("| Axis | Score | Weight | Evidence |")
    lines.append("|------|-------|--------|----------|")
    for s in report.scores.all_axes:
        evidence_summary = "; ".join(
            f'"{e.quote[:60]}" — {e.observation[:80]}' for e in s.evidence[:2]
        )
        lines.append(f"| {s.axis.value.title()} | {s.score} | {s.weight} | {evidence_summary} |")
    lines.append(f"\n**Aggregate:** {report.scores.aggregate}")
    if any(s.note for s in report.scores.all_axes):
        lines.append("\n**Notes:**")
        for s in report.scores.all_axes:
            if s.note:
                lines.append(f"- {s.axis.value.title()}: {s.note}")
    lines.append("")

    # 3. Strengths & Weaknesses
    lines.append("## 3. Strengths & Weaknesses")
    if report.strengths:
        lines.append("### Strengths")
        for st in report.strengths:
            lines.append(f"- {st}")
    if report.weaknesses:
        lines.append("### Weaknesses")
        for w in report.weaknesses:
            ev = w.evidence[0].quote[:80] if w.evidence else ""
            lines.append(f"- **{w.axis.value.title()}** ({w.severity}): {w.description}")
            if ev:
                lines.append(f"  - Evidence: _{ev}_")
    else:
        lines.append("- No major weaknesses identified.")
    lines.append("")

    # 4. Restructure
    lines.append("## 4. Restructure")
    lines.append(f"_Time budget: {report.roadmap.time_minutes} minutes (~{report.roadmap.time_minutes * 130} words)_")
    for item in report.roadmap.outline:
        lines.append(f"- {item}")
    lines.append("")

    # 5. Passage Rewrites
    lines.append("## 5. Passage Rewrites")
    if report.roadmap.rewrites:
        for r in report.roadmap.rewrites:
            lines.append(f"### {r.axis.value.title()} — {r.rationale}")
            lines.append(f"**Before:** {r.before}")
            lines.append(f"**After:** {r.after}")
            lines.append("")
    else:
        lines.append("- No passage rewrites generated (script not provided or no weaknesses).")
    lines.append("")

    # 6. Delivery Drills
    lines.append("## 6. Delivery Drills")
    if report.roadmap.drills:
        for d in report.roadmap.drills:
            lines.append(f"- **{d.title}** ({d.axis.value.title()}, effort={d.effort}, impact={d.impact})")
            lines.append(f"  - {d.description}")
            lines.append(f"  - Frequency: {d.frequency}")
    else:
        lines.append("- No drills needed.")
    lines.append("")

    # 7. Sources & Currency
    lines.append("## 7. Sources & Currency")
    if report.offline:
        lines.append("- ⚠️ Offline mode: analysis used local heuristics and SECOND-KNOWLEDGE-BRAIN.md only.")
    else:
        lines.append("- Analysis used local heuristics and SECOND-KNOWLEDGE-BRAIN.md.")
    if report.sources:
        lines.append("### Cited sources")
        for src in report.sources:
            lines.append(f"- {src}")
    else:
        lines.append("- No external sources fetched; knowledge brain is current seed.")
    lines.append("")

    return "\n".join(lines)
