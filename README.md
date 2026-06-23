# Communication & Presentation Coach

A production-grade harness that analyzes a speech or presentation against named
rhetoric and structure frameworks, scores it on four axes, and produces a
coaching roadmap with framework-based rewrites and drills.

## Quick start

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e .
```

Run a coaching report:

```bash
python -m communication_presentation_coach.main \
  --audience "first-year engineering students" \
  --purpose inform \
  --format class \
  --time 20 \
  --script talk.md
```

Or use the package API:

```python
from communication_presentation_coach import run_coaching_pipeline

report = run_coaching_pipeline(
    audience="Series A investors",
    purpose="persuade",
    format="pitch",
    time_minutes=5,
    script="Our startup solves...",
)
print(report.scores.aggregate)
```

## Architecture

```
intake → select_frameworks → score_talk → build_roadmap → render_markdown
```

- **sub-profile-intake** — validate audience, purpose, format, time, script.
- **sub-framework-selector** — match purpose/format to ≥2 named frameworks.
- **sub-scoring-engine** — deterministic, evidence-cited scores on structure,
  persuasion, clarity, and observable delivery.
- **sub-improvement-roadmap** — framework outline, passage rewrites, drills.

## Knowledge pipeline

`tools/knowledge_updater.py` appends deduplicated communication/persuasion entries
to `SECOND-KNOWLEDGE-BRAIN.md`. Run with `--dry-run` to preview without writing.

```bash
python tools/knowledge_updater.py --dry-run
```

## Tests

```bash
pip install -e .[dev]
pytest
```

## License

MIT
