# PROJECT-detail.md — Communication & Presentation Skills Coach (Idea 65)

## Executive Summary
A harness that analyzes a speech/presentation against named rhetoric and structure frameworks, scores content, persuasion, clarity, and observable delivery, and emits a coaching roadmap with rewrites and drills.

## Problem Statement
Presenters get vague feedback ("be more confident"). This skill provides framework-grounded, specific, actionable analysis.

## Target Users & Use Cases
- **Professional:** "Review my keynote script" → structure + persuasion feedback.
- **Founder:** "Tighten my pitch narrative" → Minto/Monroe restructure.
- **Student:** "Improve my class presentation" → clarity + delivery drills.

## Harness Architecture
```
/communication-presentation-coach
  → sub-profile-intake      (audience, purpose, format)   [gate: audience + purpose set]
  → sub-framework-selector  (rhetoric/structure)          [gate: ≥2 named frameworks]
  → sub-scoring-engine      (4-axis scoring)              [gate: each axis evidence]
  → sub-improvement-roadmap (rewrites + drills)           [gate: each weakness addressed]
  → [main] synthesize
```

## Full Sub-Skill Catalog
| Sub-skill | Purpose | Inputs | Outputs | Tools | Gate |
|-----------|---------|--------|---------|-------|------|
| sub-profile-intake | Context | audience, purpose, script | profile | Read | Audience + purpose set |
| sub-framework-selector | Pick frameworks | format, purpose | framework set | Read, WebSearch | ≥2 named frameworks |
| sub-scoring-engine | Score talk | script | axis scores | Read | Each axis cites evidence |
| sub-improvement-roadmap | Improve | scores | rewrites + drills | Write | Each weakness addressed |

## Skill File Format Specification
Per Claude skill standard; see skills/main.md.

## E2E Execution Flow
1. Intake: audience, purpose (inform/persuade/inspire), format, time limit, script/notes. 2. Selector picks frameworks (ethos/pathos/logos, Minto Pyramid, Monroe's Motivated Sequence, storytelling arc). 3. Score structure (signposting, flow), persuasion (rhetorical balance, evidence), clarity (jargon, conciseness), delivery (observable cues only). 4. Roadmap: restructure with the chosen framework, rewrite weak passages, and prescribe delivery drills. 5. Render.
Error handling: no script → coach on outline + request draft; delivery from text only (note limit); offline → use brain + flag.

## SECOND-KNOWLEDGE-BRAIN Integration
Sources: rhetoric/communication literature, Minto, TED/Toastmasters, ERIC. Weekly append.

## Supporting Tools Spec
`knowledge_updater.py`: queries on communication/persuasion research; weekly cron; dedupe by hash.

## Quality Gates
- Each scoring axis cites specific evidence from the script.
- Delivery feedback limited to observable cues.
- Roadmap addresses each identified weakness; offline flagged.

## Test Scenarios (summary)
1. Keynote structure. 2. Pitch narrative (Minto). 3. Persuasive talk (ethos/pathos/logos). 4. Jargon-heavy clarity fix. 5. Delivery-from-text limit. (Full set in tests/.)

## Key Design Decisions
1. Named rhetoric frameworks. 2. Delivery limited to observable cues. 3. Evidence-cited scoring. 4. Restructure + drills. 5. Purpose-driven framework choice.
