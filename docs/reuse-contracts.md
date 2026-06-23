# Cross-Skill Reuse Contracts

This skill (`communication-presentation-coach`, Idea 65) exposes two reusable
contracts for related skills:

- **Idea 57** — likely a writing/communication coach.
- **Idea 60** — likely negotiation or persuasion training.
- **Idea 96** — likely leadership/storytelling coach.
- **Idea 124** — likely career interviewing/pitch coach.
- **Idea 156** — likely team standup/technical communication coach.
- **Idea 193** — likely executive presence or personal brand coach.

## Shared Contract 1: Profile Intake

Located in `src/communication_presentation_coach/profile_intake.py`.

```python
from communication_presentation_coach.profile_intake import intake

profile = intake(
    audience="target audience description",
    purpose="inform | persuade | inspire",
    format="keynote | pitch | standup | class | panel",
    time_minutes=20,
    script="optional script",
    notes="optional notes",
)
```

Reusing skills may extend the `Format` enum locally but must preserve the three
required fields: `audience`, `purpose`, `time_minutes`.

## Shared Contract 2: Framework Selector

Located in `src/communication_presentation_coach/framework_selector.py`.

```python
from communication_presentation_coach.framework_selector import select_frameworks

frameworks = select_frameworks(profile, minimum=2)
```

Reusing skills can call this with a profile matching the intake contract to get
≥2 named frameworks. The selector returns `Framework` objects with `name`,
`description`, `best_for`, `criteria`, and `citations`.

## Integration Notes
- Skills 57, 60, 96, 124, 156, 193 should import the package as a dependency or
  copy the intake/selector modules under their own namespace with attribution.
- Keep `Purpose` and `Format` enums aligned to avoid impedance mismatches.
- Extend via composition rather than editing these core contracts.
