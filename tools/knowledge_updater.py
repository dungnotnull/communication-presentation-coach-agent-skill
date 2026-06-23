#!/usr/bin/env python3

"""knowledge_updater.py — Communication & Presentation Coach (Idea 65)

Crawl communication/rhetoric/persuasion sources, score by relevance,
append deduplicated entries to SECOND-KNOWLEDGE-BRAIN.md.

Run:
    python tools/knowledge_updater.py [--dry-run] [--json path.json]
Schedule: weekly cron.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import logging
import pathlib
import re
from dataclasses import asdict, dataclass
from typing import Sequence

logger = logging.getLogger("knowledge_updater")

DEFAULT_BRAIN = pathlib.Path(__file__).resolve().parent.parent / "SECOND-KNOWLEDGE-BRAIN.md"

SOURCES = [
    {"name": "ERIC", "url": "https://eric.ed.gov/?q=communication+skills"},
    {"name": "TED", "url": "https://blog.ted.com/"},
    {"name": "Toastmasters", "url": "https://www.toastmasters.org/magazine"},
]
KEYWORDS = {
    "communication",
    "presentation",
    "persuasion",
    "rhetoric",
    "speech",
    "storytelling",
    "delivery",
    "clarity",
    "argument",
    "speaking",
    "public speaking",
    "cognitive load",
}


@dataclass(frozen=True)
class Entry:
    """A candidate knowledge-brain entry."""

    title: str
    source: str
    url: str
    date: str
    score: float = 0.0
    excerpt: str = ""

    def hash(self) -> str:
        """Stable 12-char hash for deduplication."""
        payload = (self.url + "|" + self.title).encode("utf-8")
        return hashlib.sha256(payload).hexdigest()[:12]


def fetch_with_requests(url: str, timeout: int = 15) -> str:
    """Fetch URL text using requests; raises on failure."""
    import requests

    headers = {"User-Agent": "communication-presentation-coach-knowledge-updater/0.1.0"}
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    content_type = resp.headers.get("Content-Type", "").lower()
    if "html" in content_type:
        return _extract_text_from_html(resp.text)
    return resp.text


def _extract_text_from_html(html: str) -> str:
    """Minimal HTML-to-text extractor; no external dependencies."""
    text = re.sub(r"<script[^>]*>[\s\S]*?</script>", " ", html, flags=re.IGNORECASE)
    text = re.sub(r"<style[^>]*>[\s\S]*?</style>", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def fetch_with_crawl4ai(url: str) -> str:
    """Optional crawl4ai fetcher."""
    from crawl4ai import WebCrawler  # type: ignore

    crawler = WebCrawler()
    crawler.warmup()
    result = crawler.run(url=url)
    return getattr(result, "markdown", "") or ""


def fetch_source(source: dict, use_crawl4ai: bool = False) -> list[Entry]:
    """Fetch a source and extract candidate entries."""
    url = source["url"]
    try:
        if use_crawl4ai:
            text = fetch_with_crawl4ai(url)
        else:
            text = fetch_with_requests(url)
    except Exception as exc:
        logger.warning("Fetch failed for %s: %s", source["name"], exc)
        return []

    today = dt.date.today().isoformat()
    out: list[Entry] = []
    for line in text.splitlines():
        stripped = line.strip("#* -\t").strip()
        if 25 < len(stripped) < 220 and any(k in stripped.lower() for k in KEYWORDS):
            out.append(
                Entry(
                    title=stripped,
                    source=source["name"],
                    url=url,
                    date=today,
                    excerpt=stripped[:200],
                )
            )
    return out


def relevance_score(entry: Entry) -> float:
    """Score an entry by keyword overlap."""
    text = (entry.title + " " + entry.excerpt).lower()
    return sum(1 for k in KEYWORDS if k in text)


def existing_hashes(brain_text: str) -> set[str]:
    """Read hashes already present in the brain file."""
    return set(re.findall(r"<!--h:([0-9a-f]{12})-->", brain_text))


def format_entries(entries: Sequence[Entry]) -> str:
    """Format entries for appending to SECOND-KNOWLEDGE-BRAIN.md."""
    today = dt.date.today().isoformat()
    lines = [f"\n### Auto-update {today}\n"]
    for e in entries:
        h = e.hash()
        lines.append(f"- [{e.date}] {e.title} — {e.source} — {e.url} <!--h:{h}-->")
    return "\n".join(lines) + "\n"


def write_brain(path: pathlib.Path, entries: Sequence[Entry]) -> int:
    """Append formatted entries to the brain file, creating it if needed."""
    block = format_entries(entries)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(block)
    return len(entries)


def main() -> int:
    parser = argparse.ArgumentParser(description="Update SECOND-KNOWLEDGE-BRAIN.md")
    parser.add_argument("--dry-run", action="store_true", help="Preview entries without writing")
    parser.add_argument("--json", metavar="PATH", help="Write new entries as JSON to PATH")
    parser.add_argument("--brain", default=str(DEFAULT_BRAIN), help="Path to knowledge brain")
    parser.add_argument(
        "--crawl4ai", action="store_true", help="Use crawl4ai instead of requests"
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable debug logging")
    args = parser.parse_args()

    level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(level=level, format="%(levelname)s: %(message)s")

    brain_path = pathlib.Path(args.brain)
    brain_text = brain_path.read_text(encoding="utf-8") if brain_path.exists() else ""
    seen = existing_hashes(brain_text)

    collected: list[Entry] = []
    for source in SOURCES:
        collected.extend(fetch_source(source, use_crawl4ai=args.crawl4ai))

    collected.sort(key=relevance_score, reverse=True)
    new_entries: list[Entry] = []
    for entry in collected:
        h = entry.hash()
        if h in seen:
            continue
        seen.add(h)
        new_entries.append(entry)

    if not new_entries:
        logger.info("No new entries found.")
        return 0

    logger.info("Found %d new entries.", len(new_entries))

    if args.dry_run:
        print(format_entries(new_entries))
        return 0

    count = write_brain(brain_path, new_entries)
    logger.info("Appended %d entries to %s", count, brain_path)

    if args.json:
        json_path = pathlib.Path(args.json)
        with json_path.open("w", encoding="utf-8") as fh:
            json.dump([asdict(e) for e in new_entries], fh, indent=2, ensure_ascii=False)
        logger.info("Wrote JSON to %s", json_path)

    return count


if __name__ == "__main__":
    raise SystemExit(main())
