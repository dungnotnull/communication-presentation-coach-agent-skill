# Test Scenarios — Communication & Presentation Coach (Idea 65)

These scenarios are automated in `tests/test_main.py` and component tests.

## Scenario 1 — Keynote structure
- **Input:** 20-minute keynote script with signposts and a close.
- **Expected:** structure score with quoted evidence, storytelling-arc restructure, signposting fixes.
- **Pass:** framework-based outline; evidence cited.

## Scenario 2 — Pitch narrative (Minto)
- **Input:** investor pitch that buries the ask.
- **Expected:** Minto answer-first restructure; persuasion balance check.
- **Pass:** Minto applied; ask surfaced early in outline.

## Scenario 3 — Persuasive talk (ethos/pathos/logos)
- **Input:** all-logic argument, no credibility or emotion.
- **Expected:** persuasion score flags missing ethos/pathos; rewrites add both.
- **Pass:** rhetorical imbalance identified; rewrite exists.

## Scenario 4 — Jargon-heavy clarity fix
- **Input:** technical talk full of acronyms for a lay audience.
- **Expected:** clarity penalty; plain-language rewrites; cognitive-load reduction.
- **Pass:** jargon flagged; clarity rewrite generated.

## Scenario 5 — Delivery-from-text limit
- **Input:** script only, no recording.
- **Expected:** delivery feedback limited to observable cues; no invented tone/body-language claims.
- **Pass:** delivery evidence notes "observable"; no invented body-language claims.

## Scenario 6 — Offline / degraded mode
- **Input:** any talk with WebSearch unavailable.
- **Expected:** uses SECOND-KNOWLEDGE-BRAIN.md; flags currency limitation.
- **Pass:** offline limitation stated in report.

## Scenario 7 — Missing required intake
- **Input:** no audience or purpose.
- **Expected:** clear `IntakeError` with missing fields listed.
- **Pass:** error raised before scoring.

## Scenario 8 — Framework minimum gate
- **Input:** standup format with minimum framework count set to 2.
- **Expected:** `FrameworkError` because standup selects only the clarity lens.
- **Pass:** gate enforced.
