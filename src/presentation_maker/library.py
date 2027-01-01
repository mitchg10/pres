"""Finding presentations and posters on disk, and moving them between folders.

An entry is a directory holding an `index.qmd`, either directly under its base
(`presentations/x`) or one folder down (`presentations/talks/x`). Everything here takes
the base directory, so it works on any tree.
"""

from __future__ import annotations

import os.path
import re
from pathlib import Path, PurePosixPath

from presentation_maker.models import safe_slug

__all__ = [
    "TOP_LEVEL",
    "EntryNotFoundError",
    "LibraryError",
    "entry_dirs",
    "folder_of",
    "move",
    "normalize_folder",
    "qualified",
    "resolve",
]

SOURCE_NAME = "index.qmd"
TOP_LEVEL = "."

_REWRITE_SUFFIXES = {".yml", ".yaml", ".qmd", ".scss", ".html"}
_BUILD_DIRS = {"index_files", ".quarto", "_site"}
_PARENT_PATH_RE = re.compile(r"(?<![\w./-])(?:\.\./)+[\w./-]*")


class LibraryError(ValueError):
    """A deck could not be found or moved; the message is fit to show the user."""


class EntryNotFoundError(LibraryError):
    """No entry has that name."""


def entry_dirs(base: Path) -> tuple[Path, ...]:
    """Every entry under `base`, sorted by path."""
    top = {source.parent for source in base.glob(f"*/{SOURCE_NAME}")}
    foldered = {
        source.parent
        for source in base.glob(f"*/*/{SOURCE_NAME}")
        if source.parent.parent not in top
    }
    return tuple(sorted(top | foldered))


def folder_of(base: Path, entry: Path) -> str:
    """The folder an entry is filed under, or "" at the top level."""
    return "" if entry.parent == base else entry.parent.name


def qualified(base: Path, entry: Path) -> str:
    """`folder/slug`, or just `slug` at the top level."""
    return entry.relative_to(base).as_posix()


def resolve(base: Path, name: str) -> Path:
    """The entry called `name`, given as `slug` or `folder/slug`.

    Matches against the entries that exist rather than joining `name` onto a path, so
    a name like `../x` can never reach outside `base`.
    """
    wanted = name.replace("\\", "/").rstrip("/")
    entries = entry_dirs(base)
    exact = [entry for entry in entries if qualified(base, entry) == wanted]
    matches = exact or [entry for entry in entries if entry.name == wanted]
    if not matches:
        raise EntryNotFoundError(f"Nothing named '{name}' in {base.name}/.")
    if len(matches) > 1:
        options = ", ".join(qualified(base, entry) for entry in matches)
        raise LibraryError(f"'{name}' is ambiguous. Use one of: {options}")
    return matches[0]


def normalize_folder(base: Path, folder: str) -> str:
    """Validate a folder name, returning its on-disk form (`TOP_LEVEL` for none)."""
    if folder == TOP_LEVEL:
        return TOP_LEVEL
    if "/" in folder or "\\" in folder:
        raise LibraryError("Folders are one level deep; use a name without slashes.")
    cleaned = safe_slug(folder)
    if not cleaned:
        raise LibraryError(f"'{folder}' is not a usable folder name.")
    if (base / cleaned / SOURCE_NAME).exists():
        raise LibraryError(f"'{cleaned}' is already a deck, so it cannot be a folder.")
    return cleaned


def move(base: Path, name: str, folder: str) -> Path:
    """File an entry under `folder` (`"."` for the top level); returns its new path."""
    source = resolve(base, name)
    cleaned = normalize_folder(base, folder)
    target = base / source.name if cleaned == TOP_LEVEL else base / cleaned / source.name
    if target.exists():
        raise LibraryError(f"{qualified(base, target)} already exists.")

    # Read and rewrite everything before touching the disk, so an unreadable file
    # fails the move while the deck is still intact.
    rewrites = _rewrites(source, target)
    target.parent.mkdir(parents=True, exist_ok=True)
    source.rename(target)
    for relative, content in rewrites.items():
        (target / relative).write_bytes(content)
    _remove_if_empty(source.parent, base)
    return target


def _rewrites(source: Path, target: Path) -> dict[Path, bytes]:
    """New contents for each source file whose shared paths change with the move."""
    changed: dict[Path, bytes] = {}
    for path in source.rglob("*"):
        relative = path.relative_to(source)
        if not _is_source_file(path, relative):
            continue
        # Bytes in, bytes out: text mode would rewrite line endings on Windows.
        before = path.read_bytes()
        after = _repoint(before.decode("utf-8"), source, target).encode("utf-8")
        if after != before:
            changed[relative] = after
    return changed


def _is_source_file(path: Path, relative: Path) -> bool:
    return (
        path.suffix in _REWRITE_SUFFIXES
        and path.is_file()
        and not _BUILD_DIRS.intersection(relative.parts)
        and relative.as_posix() != "index.html"
        and not path.name.endswith("-standalone.html")
    )


def _repoint(text: str, source: Path, target: Path) -> str:
    """Rewrite `../` paths that leave the deck so they reach the same place from `target`.

    Paths resolve from the deck root even inside `partials/`, because Quarto splices
    partials textually (see `deck.project.resolve_asset`).
    ponytail: an `@import "../x"` in a nested .scss resolves from its own directory
    instead; no deck has one.
    """

    def replace(match: re.Match[str]) -> str:
        written = match.group(0)
        shared = Path(os.path.normpath(source / PurePosixPath(written)))
        if shared == source or source in shared.parents:
            return written
        repointed = Path(os.path.relpath(shared, target)).as_posix()
        return repointed + ("/" if written.endswith("/") else "")

    return _PARENT_PATH_RE.sub(replace, text)


def _remove_if_empty(folder: Path, base: Path) -> None:
    if folder == base:
        return
    leftovers = [child for child in folder.iterdir() if child.name != ".DS_Store"]
    if leftovers:
        return
    (folder / ".DS_Store").unlink(missing_ok=True)
    folder.rmdir()
