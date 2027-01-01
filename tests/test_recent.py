"""Preview history: what `--recent` reopens."""

from __future__ import annotations

from pathlib import Path

import pytest

from presentation_maker import recent


def test_no_history_is_empty(tmp_path: Path) -> None:
    assert recent.load(tmp_path) == ()


def test_latest_comes_first_without_duplicates(tmp_path: Path) -> None:
    for slug in ("a", "b", "a"):
        recent.record(tmp_path, "presentation", slug)
    recent.record(tmp_path, "poster", "a")
    assert recent.load(tmp_path) == (("poster", "a"), ("presentation", "a"), ("presentation", "b"))


def test_history_is_capped(tmp_path: Path) -> None:
    for n in range(recent.LIMIT + 5):
        recent.record(tmp_path, "presentation", f"d{n}")
    assert len(recent.load(tmp_path)) == recent.LIMIT


@pytest.mark.parametrize("content", ["{", "null", "[1]", '[{"kind": "x"}]', '[{"kind": 1, "slug": 2}]'])
def test_a_corrupt_file_counts_as_empty(tmp_path: Path, content: str) -> None:
    (tmp_path / recent.FILENAME).write_text(content)
    assert recent.load(tmp_path) == ()
    recent.record(tmp_path, "poster", "p")
    assert recent.load(tmp_path) == (("poster", "p"),)
