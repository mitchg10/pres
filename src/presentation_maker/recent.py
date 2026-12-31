"""Which presentations and posters were previewed most recently.

Entries are stored by kind and slug rather than path, so they survive `pres move`.
"""

from __future__ import annotations

import json
from pathlib import Path

__all__ = ["FILENAME", "LIMIT", "load", "record"]

FILENAME = ".pres-recent.json"
LIMIT = 10


def load(root: Path) -> tuple[tuple[str, str], ...]:
    """(kind, slug) pairs, latest first. A missing or damaged file is no history."""
    try:
        raw = json.loads((root / FILENAME).read_text(encoding="utf-8"))
        entries = tuple((item["kind"], item["slug"]) for item in raw)
    except (OSError, ValueError, TypeError, KeyError):
        return ()
    return entries if all(isinstance(part, str) for pair in entries for part in pair) else ()


def record(root: Path, kind: str, slug: str) -> None:
    """Put an entry at the front of the history."""
    latest = (kind, slug)
    entries = (latest, *(entry for entry in load(root) if entry != latest))[:LIMIT]
    payload = [{"kind": k, "slug": s} for k, s in entries]
    (root / FILENAME).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
