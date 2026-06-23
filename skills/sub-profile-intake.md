---
name: sub-profile-intake
description: Capture audience, purpose, format, time limit, and the script/notes for the talk.
---

## Purpose
Set the rhetorical situation that shapes framework choice and scoring.

## Inputs
- `audience` (required): who is listening and what they care about.
- `purpose` (required): `inform` | `persuade` | `inspire`.
- `format` (required): `keynote` | `pitch` | `standup` | `class` | `panel`.
- `time_minutes` (required): positive integer time limit.
- `script` (optional): full draft, transcript, or bullet outline.
- `notes` (optional): speaker notes or extra context.

## Process
1. Confirm audience and purpose (drives framework choice).
2. Capture format and time constraint.
3. Collect the script; if absent, note that scoring will be outline-level until a draft is provided.
4. Block if audience or purpose is undefined.

## Outputs
Validated `Profile` object: `{audience, purpose, format, time_minutes, script, notes, has_script}`.

## Implementation
- Source: `src/communication_presentation_coach/profile_intake.py`
- Function: `intake(audience, purpose, format, time_minutes, script, notes)`
- Validation: raises `IntakeError` on missing/invalid fields.

## Quality Gate
- Audience and purpose explicitly set and non-empty.

## Cross-skill Contract
Same contract is shared with skills 57, 60, 96, 124, 156, 193: see `docs/reuse-contracts.md`.
