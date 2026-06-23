---
name: sub-scoring-engine
description: Score a talk on structure, persuasion, clarity, and observable delivery with evidence quoted from the script.
---

## Purpose
Produce evidence-cited axis scores.

## Inputs
- Validated `Profile` with script or notes.
- Selected `Framework` list (used for framework-specific expectations).

## Axes & Weights
| Axis | Weight | Framework |
|------|--------|-----------|
| Structure & flow | 30% | Minto/Monroe/arc |
| Persuasion | 25% | ethos/pathos/logos |
| Clarity & conciseness | 25% | cognitive load |
| Delivery (observable) | 20% | pacing/signposting |

## Process
1. For each axis, quote specific lines as evidence and score.
2. Check rhetorical balance (over-logos and no pathos, etc.).
3. Flag jargon, filler words, hedges, and missing signposting.
4. For delivery, use only described cues — never invent body language or vocal tone.

## Outputs
`AxisScores` with four `AxisScore` objects, each containing score, weight, evidence list, and note.

## Implementation
- Source: `src/communication_presentation_coach/scoring_engine.py`
- Function: `score_talk(profile, frameworks, offline=False)`
- Heuristics: signpost detection, rhetorical-balance markers, sentence length, acronym density, readability proxy, filler-word counts.

## Quality Gate
- Every axis cites specific evidence from the script.
- Delivery feedback grounded only in observable input.
