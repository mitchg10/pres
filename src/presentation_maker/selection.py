"""Choosing a presentation or poster: by name, by Tab, from a picker, or the last one.

Sits between the CLI and `library`, which knows paths but not the two kinds of entry.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import questionary

from presentation_maker import generator, library, poster_generator, recent

__all__ = [
    "ANY",
    "POSTER",
    "PRESENTATION",
    "Entry",
    "complete_folder",
    "completer",
    "find",
    "last_previewed",
    "pick",
    "prompt_folder",
]

PRESENTATION = "presentation"
POSTER = "poster"
ANY = (PRESENTATION, POSTER)


@dataclass(frozen=True)
class Entry:
    kind: str
    base: Path
    path: Path

    @property
    def slug(self) -> str:
        return self.path.name

    @property
    def folder(self) -> str:
        return library.folder_of(self.base, self.path)

    @property
    def label(self) -> str:
        return library.qualified(self.base, self.path)


def base_dir(kind: str) -> Path:
    return generator.get_posters_dir() if kind == POSTER else generator.get_presentations_dir()


def find(name: str, kinds: tuple[str, ...]) -> Entry:
    """The entry called `name`; earlier kinds win when two share a slug."""
    for kind in kinds:
        base = base_dir(kind)
        try:
            return Entry(kind, base, library.resolve(base, name))
        except library.EntryNotFoundError:
            continue
    raise library.EntryNotFoundError(f"No {' or '.join(kinds)} named '{name}'.")


def last_previewed(kinds: tuple[str, ...]) -> Entry:
    """The most recently previewed entry that still exists."""
    history = _recent_entries(kinds)
    if not history:
        raise library.EntryNotFoundError(
            f"No recent {' or '.join(kinds)} yet. Preview one by name first."
        )
    return history[0]


def pick(kinds: tuple[str, ...]) -> Entry | None:
    """Ask which entry to use, most recent first. None if the user cancels."""
    history = _recent_entries(kinds)
    entries = (*history, *(entry for entry in _entries(kinds) if entry not in history))
    if not entries:
        raise library.EntryNotFoundError(f"No {' or '.join(kinds)} found.")
    if not sys.stdin.isatty():
        names = "\n".join(f"  {entry.label}" for entry in entries)
        raise library.LibraryError(f"Give a name, or use --recent. Available:\n{names}")

    titles = _titles()
    return questionary.select(
        "Preview which one? (type to filter)",
        choices=[
            questionary.Choice(_choice_title(entry, titles), value=entry) for entry in entries
        ],
        use_search_filter=True,
        use_jk_keys=False,
    ).ask()


def completer(*kinds: str) -> Callable[[str], list[tuple[str, str]]]:
    """A Typer `autocompletion` callback offering slugs, or `folder/slug` names.

    The help text is the folder, never the deck title: Typer's zsh script passes this
    output through `eval`, and titles hold quotes. It is never empty because PowerShell
    rejects a blank tooltip.
    """

    def complete(incomplete: str) -> list[tuple[str, str]]:
        try:
            entries = _entries(kinds)
        except RuntimeError:  # outside the project: nothing to offer
            return []
        typed = incomplete.replace("\\", "/")
        by_slug = [(e.slug, e.folder or e.kind) for e in entries if e.slug.startswith(typed)]
        return by_slug or [
            (e.label, e.folder or e.kind) for e in entries if e.label.startswith(typed)
        ]

    return complete


def complete_folder(incomplete: str) -> list[str]:
    """Typer callback offering the folders already in use."""
    try:
        folders = {entry.folder for entry in _entries(ANY)}
    except RuntimeError:
        return []
    return sorted(folder for folder in folders if folder and folder.startswith(incomplete))


def prompt_folder(kind: str) -> str:
    """Ask where to file a new entry; `library.TOP_LEVEL` when left blank."""
    base = base_dir(kind)
    folders = sorted({entry.folder for entry in _entries((kind,))} - {""})

    def validate(answer: str) -> bool | str:
        try:
            library.normalize_folder(base, answer.strip() or library.TOP_LEVEL)
        except library.LibraryError as error:
            return str(error)
        return True

    hint = f" [{', '.join(folders)}]" if folders else ""
    answer = questionary.text(f"Folder (blank for none){hint}:", validate=validate).ask()
    return (answer or "").strip() or library.TOP_LEVEL


def _entries(kinds: tuple[str, ...]) -> tuple[Entry, ...]:
    return tuple(
        Entry(kind, base, path)
        for kind in kinds
        for base in (base_dir(kind),)
        for path in library.entry_dirs(base)
    )


def _recent_entries(kinds: tuple[str, ...]) -> tuple[Entry, ...]:
    by_key = {(entry.kind, entry.slug): entry for entry in _entries(kinds)}
    history = recent.load(generator.project_root())
    return tuple(by_key[key] for key in history if key in by_key)


def _titles() -> dict[str, str]:
    listed = (*generator.list_presentations(), *poster_generator.list_posters())
    return {item["path"]: item["title"] for item in listed}


def _choice_title(entry: Entry, titles: dict[str, str]) -> str:
    suffix = " (poster)" if entry.kind == POSTER else ""
    return f"{entry.label}{suffix} — {titles.get(str(entry.path), entry.slug)}"
