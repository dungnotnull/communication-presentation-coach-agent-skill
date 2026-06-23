---
name: sub-framework-selector
description: Select rhetoric and structure frameworks appropriate to the talk's purpose and format.
---

## Purpose
Choose ≥2 named frameworks to structure and evaluate the talk.

## Inputs
- Validated `Profile` (purpose, format, audience).
- Optional `KnowledgeBrain` reader for `SECOND-KNOWLEDGE-BRAIN.md`.

## Selection Rules
1. Persuasive → Monroe's Motivated Sequence + Aristotle's ethos/pathos/logos.
2. Business/informative → Minto Pyramid Principle (answer-first).
3. Inspirational → Storytelling arc + ethos/pathos/logos.
4. Pitch → always include Minto Pyramid Principle.
5. Always include the Cognitive load & signposting lens.
6. Cite each framework from `SECOND-KNOWLEDGE-BRAIN.md`.

## Outputs
Framework set: list of `Framework` objects with name, description, best_for, criteria, citations.

## Implementation
- Source: `src/communication_presentation_coach/framework_selector.py`
- Function: `select_frameworks(profile, brain=None, minimum=2)`
- Raises `FrameworkError` if fewer than `minimum` frameworks are produced.

## Quality Gate
- ≥2 named frameworks matched to purpose, each citable.

## Cross-skill Contract
Same selector logic can be reused by skills 57, 60, 96, 124, 156, 193 when the input is a communication/presentation profile. See `docs/reuse-contracts.md`.
