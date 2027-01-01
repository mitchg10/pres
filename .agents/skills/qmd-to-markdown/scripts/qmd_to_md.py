#!/usr/bin/env python3
"""Render a deck's index.qmd to GitHub-flavored markdown beside it.

Usage: qmd_to_md.py <slug | deck dir | path/to/file.qmd>

Writes <slug>.md in the deck's own folder. The source .qmd is never modified: speaker
notes are rewritten into blockquotes on a temporary copy (Quarto's gfm writer drops
`::: notes` divs), and that copy is rendered and deleted.
"""

import re
import subprocess
import sys
from pathlib import Path

from presentation_maker import library

REPO = Path(__file__).resolve().parents[4]
PRESENTATIONS = REPO / "presentations"
FENCE = re.compile(r"^(:{3,})\s*(.*?)\s*$")


def resolve(target: str) -> tuple[Path, Path]:
    """Return (deck_dir, qmd_path) for a slug, directory, or .qmd path."""
    path = Path(target).expanduser()
    if path.suffix == ".qmd" and path.is_file():
        return path.resolve().parent, path.resolve()
    if (path / "index.qmd").is_file():
        return path.resolve(), (path / "index.qmd").resolve()
    try:
        deck = library.resolve(PRESENTATIONS, target)
        return deck, deck / "index.qmd"
    except library.EntryNotFoundError:
        pass
    except library.LibraryError as error:
        sys.exit(f"error: {error}")
    slugs = sorted(deck.name for deck in library.entry_dirs(PRESENTATIONS))
    sys.exit(f"error: no deck found for '{target}'. Known decks: {', '.join(slugs)}")


def notes_to_blockquotes(text: str) -> str:
    """Rewrite `::: notes` divs as '> **Notes:**' blockquotes."""
    out: list[str] = []
    in_fence_code = False
    notes_colons = 0  # colon count of the open notes fence, 0 when outside
    for line in text.splitlines():
        if line.startswith("```"):
            in_fence_code = not in_fence_code
        match = None if in_fence_code else FENCE.match(line)
        if notes_colons:
            if match and not match.group(2) and len(match.group(1)) >= notes_colons:
                notes_colons = 0
                out.append("")
            else:
                out.append(f"> {line}".rstrip())
            continue
        if match and match.group(2) in ("notes", "{.notes}"):
            notes_colons = len(match.group(1))
            out.extend(["", "> **Notes:**", ">"])
            continue
        out.append(line)
    return "\n".join(out) + "\n"


def relativize_images(markdown: str) -> str:
    """Turn project-root image links (/images/x.png) into links relative to the deck."""
    return re.sub(r"(\]\()/(images/)", r"\1../../\2", markdown)


def strip_layout_html(markdown: str) -> str:
    """Drop the <div> wrappers gfm emits for columns/cards; they carry only styling."""
    markdown = re.sub(r"^[ \t]*</?div\b[^>]*>[ \t]*\n", "", markdown, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", markdown)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    deck_dir, qmd = resolve(sys.argv[1])
    slug = deck_dir.name
    tmp = deck_dir / f"_{slug}_md_tmp.qmd"
    out = deck_dir / f"{slug}.md"
    tmp.write_text(notes_to_blockquotes(qmd.read_text()))
    try:
        result = subprocess.run(
            ["quarto", "render", tmp.name, "--to", "gfm", "--output", out.name],
            cwd=deck_dir, capture_output=True, text=True,
        )
    finally:
        tmp.unlink(missing_ok=True)
    if result.returncode != 0:
        sys.exit(f"quarto render failed:\n{result.stderr}")
    out.write_text(strip_layout_html(relativize_images(out.read_text())))
    print(f"wrote {out.relative_to(REPO)} ({len(out.read_text().splitlines())} lines)")


if __name__ == "__main__":
    main()
