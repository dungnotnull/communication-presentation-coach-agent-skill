"""Tests for knowledge updater."""
from __future__ import annotations

import pathlib

from tools import knowledge_updater as ku


def test_entry_hash_stable() -> None:
    e1 = ku.Entry(title="A", source="S", url="http://x", date="2026-06-23")
    e2 = ku.Entry(title="A", source="S", url="http://x", date="2026-06-23")
    assert e1.hash() == e2.hash()


def test_existing_hashes_parsed(tmp_path) -> None:
    text = "- [2026-06-23] Title — Source — http://x <!--h:abc123def456-->\n"
    hashes = ku.existing_hashes(text)
    assert "abc123def456" in hashes


def test_format_entries(tmp_path) -> None:
    entries = [ku.Entry(title="T", source="S", url="http://x", date="2026-06-23")]
    formatted = ku.format_entries(entries)
    assert "T" in formatted
    assert "S" in formatted
    assert "http://x" in formatted
    assert "<!--h:" in formatted


def test_write_brain(tmp_path) -> None:
    brain = tmp_path / "brain.md"
    entries = [ku.Entry(title="T", source="S", url="http://x", date="2026-06-23")]
    count = ku.write_brain(brain, entries)
    assert count == 1
    assert brain.exists()


def test_dedup_by_hash(tmp_path) -> None:
    brain = tmp_path / "brain.md"
    entries = [ku.Entry(title="T", source="S", url="http://x", date="2026-06-23")]
    ku.write_brain(brain, entries)
    # Same entry should be skipped.
    new_entries = [ku.Entry(title="T", source="S", url="http://x", date="2026-06-24")]
    seen = ku.existing_hashes(brain.read_text(encoding="utf-8"))
    assert all(e.hash() in seen for e in new_entries)


def test_extract_text_from_html() -> None:
    html = "<html><head><style>.x{color:red}</style></head><body><p>Communication skills matter.</p></body></html>"
    text = ku._extract_text_from_html(html)
    assert "Communication skills matter" in text
    assert "style" not in text.lower()
