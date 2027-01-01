"""Finding decks in folders, and moving them without breaking their paths."""

from __future__ import annotations

from pathlib import Path

import pytest

from presentation_maker import library

QUARTO = (
    "format:\n  revealjs:\n"
    "    theme: [default, brand, ../../styles/components.scss, styles.scss]\n"
    "    include-after-body:\n      - ../../gsap-kit/kit-core.html\n"
)
QMD = '---\ntitle: "T"\n---\n\n## A\n\n![](images/a.png)\n\n{{< include ../../partials/_x.qmd >}}\n'
PARTIAL = "![](../../images/qr.png) and ![](partials/../images/local.png)\n"


def _deck(path: Path) -> Path:
    (path / "partials").mkdir(parents=True)
    # newline="" keeps bytes identical on Windows, where text mode would write CRLF.
    (path / "_quarto.yml").write_text(QUARTO, encoding="utf-8", newline="")
    (path / "index.qmd").write_text(QMD, encoding="utf-8", newline="")
    (path / "partials" / "_p.qmd").write_text(PARTIAL, encoding="utf-8", newline="")
    (path / "index.html").write_text('<a href="../../styles/x.css">', encoding="utf-8")
    return path


def _snapshot(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


@pytest.fixture
def base(tmp_path: Path) -> Path:
    base = tmp_path / "presentations"
    _deck(base / "solo")
    _deck(base / "talks" / "keynote")
    return base


def test_entry_dirs_finds_top_level_and_foldered_decks(base: Path) -> None:
    assert [library.qualified(base, d) for d in library.entry_dirs(base)] == ["solo", "talks/keynote"]


def test_entry_dirs_ignores_an_index_inside_a_deck(base: Path) -> None:
    (base / "solo" / "partials" / "index.qmd").write_text("x")
    assert base / "solo" / "partials" not in library.entry_dirs(base)


def test_entry_dirs_of_a_missing_base_is_empty(tmp_path: Path) -> None:
    assert library.entry_dirs(tmp_path / "absent") == ()


@pytest.mark.parametrize("name", ["keynote", "talks/keynote", "talks\\keynote", "talks/keynote/"])
def test_resolve_accepts_short_and_qualified_names(base: Path, name: str) -> None:
    assert library.resolve(base, name) == base / "talks" / "keynote"


@pytest.mark.parametrize("name", ["nope", "talks", "", ".", "..", "../presentations/solo"])
def test_resolve_rejects_anything_that_is_not_a_deck(base: Path, name: str) -> None:
    with pytest.raises(library.EntryNotFoundError):
        library.resolve(base, name)


def test_resolve_lists_the_candidates_when_ambiguous(base: Path) -> None:
    _deck(base / "courses" / "keynote")
    with pytest.raises(library.LibraryError, match="courses/keynote, talks/keynote"):
        library.resolve(base, "keynote")


def test_move_repoints_shared_paths_and_leaves_local_ones(base: Path) -> None:
    target = library.move(base, "solo", "talks")
    assert target == base / "talks" / "solo"
    assert not (base / "solo").exists()
    config = (target / "_quarto.yml").read_text(encoding="utf-8")
    assert "../../../styles/components.scss, styles.scss" in config
    assert "- ../../../gsap-kit/kit-core.html" in config
    assert "include ../../../partials/_x.qmd" in (target / "index.qmd").read_text(encoding="utf-8")
    partial = (target / "partials" / "_p.qmd").read_text(encoding="utf-8")
    assert partial == "![](../../../images/qr.png) and ![](partials/../images/local.png)\n"
    assert "../../styles/x.css" in (target / "index.html").read_text(encoding="utf-8")


def test_move_between_folders_keeps_paths(base: Path) -> None:
    before = _snapshot(base / "talks" / "keynote")
    assert _snapshot(library.move(base, "keynote", "courses")) == before


def test_move_there_and_back_is_byte_identical(base: Path) -> None:
    before = _snapshot(base / "solo")
    library.move(base, "solo", "talks")
    assert _snapshot(library.move(base, "solo", ".")) == before


def test_move_out_of_a_folder_removes_it_when_empty(base: Path) -> None:
    library.move(base, "keynote", ".")
    assert not (base / "talks").exists()


def test_move_tidies_the_folder_name(base: Path) -> None:
    assert library.move(base, "solo", "My Talks") == base / "my-talks" / "solo"


@pytest.mark.parametrize("folder", ["a/b", "a\\b", "..", "!!!", "", "keynote-deck", "."])
def test_move_refuses_bad_destinations(base: Path, folder: str) -> None:
    _deck(base / "keynote-deck")
    before = _snapshot(base)
    with pytest.raises(library.LibraryError):
        library.move(base, "solo", folder)
    assert _snapshot(base) == before


def test_move_refuses_to_overwrite(base: Path) -> None:
    (base / "talks" / "solo").mkdir()
    with pytest.raises(library.LibraryError, match="already exists"):
        library.move(base, "solo", "talks")
