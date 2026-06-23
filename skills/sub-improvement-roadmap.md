---
name: sub-improvement-roadmap
description: Restructure the talk with the chosen framework, rewrite weak passages, and prescribe delivery drills.
---

## Purpose
Convert scores into a stronger talk and a practice plan.

## Inputs
- `AxisScores` from the scoring engine.
- List of identified `Weakness` objects.
- Selected `Framework` list.
- `Profile.time_minutes` for outline fitting.

## Process
1. Provide a framework-based outline (e.g., Monroe's sequence) fitting the time limit.
2. Rewrite the weakest passages (before→after) improving structure/persuasion/clarity.
3. Prescribe delivery drills for each observable weakness (pacing, filler reduction, signposting).
4. Tag each item with effort/impact.

## Outputs
`Roadmap` object: `{outline, rewrites, drills, time_minutes, offline}`.

## Format-Specific Outlines
- Pitch: hook → problem → solution → traction → ask.
- Keynote: hook → tension → pillars → turning point → CTA.
- Standup: yesterday → today → blockers.
- Class: objective → three concepts → summary/Q&A.
- Panel: credibility → stance → evidence → transition.

## Implementation
- Source: `src/communication_presentation_coach/roadmap.py`
- Function: `build_roadmap(profile, scores, frameworks, offline=False)`
- Raises `RoadmapError` if any weakness is unaddressed.

## Quality Gate
- Each identified weakness has a corresponding fix or drill.
- Outline fits the time limit.
