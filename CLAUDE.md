# CLAUDE.md — Communication & Presentation Skills Coach Skill (Idea 65)

**Skill name:** `communication-presentation-coach`
**Tagline:** Speech/presentation analysis scored on structure, persuasion & delivery with a coaching roadmap.
**Current phase:** Production complete (Phases 0–5).
**Source idea:** 65 — *Assess & improve communication/presentation skills by analyzing speech content, structure and persuasiveness, grounded in world-renowned communication methods, with improvement recommendations; continuously crawl papers/docs to stay current.*
**Cluster:** `career-education`

## Problem This Skill Solves
Speakers lack structured feedback on content and delivery. This skill analyzes a talk/script against named frameworks (Aristotle's ethos/pathos/logos, Minto Pyramid Principle, Monroe's Motivated Sequence, TED/storytelling structure), scores it, and emits a coaching roadmap.

## Harness Flow Summary
1. **Intake** (`sub-profile-intake`) — audience, purpose, format, time, script/notes.
2. **Framework selection** (`sub-framework-selector`) — rhetoric/structure frameworks.
3. **Scoring** (`sub-scoring-engine`) — structure/persuasion/clarity/delivery scores.
4. **Roadmap** (`sub-improvement-roadmap`) — rewrites + delivery drills.

## Sub-skills
- `sub-profile-intake.md` · `sub-framework-selector.md` · `sub-scoring-engine.md` · `sub-improvement-roadmap.md`

## Tools Required
WebSearch, WebFetch, Read, Write, Bash.

## Knowledge Sources
Rhetoric & communication literature, Minto Pyramid, Toastmasters/TED resources, ERIC, persuasion psychology (Cialdini).

## Supporting Python Tools
`tools/knowledge_updater.py` — crawl → SECOND-KNOWLEDGE-BRAIN.md with dry-run, JSON output, and deduplication.

## Production Implementation
All harness logic is implemented in `src/communication_presentation_coach/`:
- Deterministic, explainable scoring heuristics.
- Evidence-cited axis scores.
- Observable-delivery-only constraint.
- Format-specific templates: pitch, keynote, standup, class, panel.
- CLI: `python -m communication_presentation_coach.main`.
- Test suite: `pytest tests/`.

## Active Development Tasks
- [x] Scaffold deliverables.
- [x] Implement production-grade harness (intake, selector, scorer, roadmap, main).
- [x] Add format-specific templates (pitch, keynote, standup, class, panel).
- [x] Enhance knowledge updater with dry-run, JSON, requests fallback.
- [x] Real pytest test suite (≥5 scenarios + edge cases).
- [x] Cross-skill reuse contracts documented.

## Reference Docs
PROJECT-detail.md · PROJECT-DEVELOPMENT-PHASE-TRACKING.md · SECOND-KNOWLEDGE-BRAIN.md · docs/reuse-contracts.md
